package com.spora.app;

import android.Manifest;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Matrix;
import android.os.Bundle;
import android.os.SystemClock;
import android.view.View;
import android.widget.ImageButton;
import android.widget.ImageView;
import android.widget.TextView;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.camera.core.CameraInfoUnavailableException;
import androidx.camera.core.CameraSelector;
import androidx.camera.core.ImageCapture;
import androidx.camera.core.ImageCaptureException;
import androidx.camera.core.ImageProxy;
import androidx.camera.core.Preview;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import androidx.core.content.ContextCompat;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

import java.nio.ByteBuffer;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MushroomCameraActivity extends ComponentActivity {
    private static final int REVIEW_IMAGE_LIMIT = 1920;

    private enum Mode { LIVE, CONFIRM, ANALYZING, REVIEW }

    private final ExecutorService decoder = Executors.newSingleThreadExecutor();
    private Mode mode = Mode.LIVE;
    private PreviewView preview;
    private ImageView photo;
    private ImageButton shutter;
    private TextView heading;
    private TextView message;
    private View choices;
    private TextView review;
    private Bitmap captured;
    private PhotoClassifier classifier;
    private PhotoClassifier.Match match;
    private boolean inferenceFailed;
    private ProcessCameraProvider provider;
    private ImageCapture capture;
    private boolean capturing;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        setContentView(R.layout.mushroom_camera);
        View root = findViewById(R.id.camera_screen);
        ViewCompat.setOnApplyWindowInsetsListener(root, (view, insets) -> {
            var bars = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            return insets;
        });
        preview = findViewById(R.id.camera_preview);
        preview.setImplementationMode(PreviewView.ImplementationMode.COMPATIBLE);
        preview.setScaleType(PreviewView.ScaleType.FIT_CENTER);
        photo = findViewById(R.id.captured_photo);
        shutter = findViewById(R.id.camera_shutter);
        heading = findViewById(R.id.camera_heading);
        message = findViewById(R.id.camera_message);
        choices = findViewById(R.id.camera_choices);
        review = findViewById(R.id.review_photo);

        findViewById(R.id.close_camera).setOnClickListener(v -> finish());
        findViewById(R.id.retake_photo).setOnClickListener(v -> retake());
        review.setOnClickListener(v -> {
            if (mode == Mode.CONFIRM) analyzePhoto();
            else if (mode == Mode.REVIEW) {
                var intent = new Intent(this, MainActivity.class);
                if (match != null) intent.putExtra(MainActivity.PHOTO_SPECIES, match.species());
                startActivity(intent);
            }
        });
        shutter.setOnClickListener(v -> takePhoto());
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override public void handleOnBackPressed() {
                if (mode != Mode.LIVE) retake();
                else finish();
            }
        });
        preview.getPreviewStreamState().observe(this, stateOfPreview -> updateShutter());
        showMode(Mode.LIVE);

        var permission = registerForActivityResult(new ActivityResultContracts.RequestPermission(), granted -> {
            if (granted) openCamera();
            else message.setText(R.string.camera_permission_denied);
        });
        if (ContextCompat.checkSelfPermission(this, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) {
            openCamera();
        } else if (state == null) {
            permission.launch(Manifest.permission.CAMERA);
        } else {
            message.setText(R.string.camera_permission_denied);
        }
    }

    private void openCamera() {
        var request = ProcessCameraProvider.getInstance(this);
        request.addListener(() -> {
            if (isDestroyed() || isFinishing()) return;
            try {
                provider = request.get();
                bindCamera();
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                showCameraUnavailable();
            } catch (ExecutionException e) {
                showCameraUnavailable();
            }
        }, ContextCompat.getMainExecutor(this));
    }

    private void bindCamera() {
        try {
            var rear = CameraSelector.DEFAULT_BACK_CAMERA;
            if (!provider.hasCamera(rear)) {
                showCameraUnavailable();
                return;
            }
            var live = new Preview.Builder().build();
            live.setSurfaceProvider(preview.getSurfaceProvider());
            var still = new ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build();
            provider.bindToLifecycle(this, rear, live, still);
            capture = still;
            updateShutter();
        } catch (CameraInfoUnavailableException | IllegalArgumentException | IllegalStateException e) {
            showCameraUnavailable();
        }
    }

    private void showCameraUnavailable() {
        message.setText(R.string.camera_unavailable);
        updateShutter();
    }

    private void takePhoto() {
        if (!shutter.isEnabled()) return;
        capturing = true;
        updateShutter();
        message.setText(R.string.camera_capturing);
        capture.setTargetRotation(preview.getDisplay().getRotation());
        capture.takePicture(ContextCompat.getMainExecutor(this), new ImageCapture.OnImageCapturedCallback() {
            @Override public void onCaptureSuccess(ImageProxy image) {
                if (isFinishing() || isDestroyed()) {
                    image.close();
                    return;
                }
                decoder.execute(() -> {
                    Bitmap bitmap;
                    try (image) {
                        bitmap = reviewBitmap(image);
                    }
                    runOnUiThread(() -> showCapture(bitmap));
                });
            }

            @Override public void onError(ImageCaptureException error) {
                showCapture(null);
            }
        });
    }

    private static Bitmap reviewBitmap(ImageProxy image) {
        ByteBuffer jpeg = image.getPlanes()[0].getBuffer();
        byte[] bytes = new byte[jpeg.remaining()];
        jpeg.get(bytes);
        var options = new BitmapFactory.Options();
        options.inSampleSize = 1;
        int edge = Math.max(image.getWidth(), image.getHeight());
        while (edge / options.inSampleSize > REVIEW_IMAGE_LIMIT) options.inSampleSize *= 2;
        Bitmap bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.length, options);
        int rotation = image.getImageInfo().getRotationDegrees();
        if (bitmap == null || rotation == 0) return bitmap;
        var matrix = new Matrix();
        matrix.postRotate(rotation);
        Bitmap rotated = Bitmap.createBitmap(bitmap, 0, 0, bitmap.getWidth(), bitmap.getHeight(), matrix, true);
        if (rotated != bitmap) bitmap.recycle();
        return rotated;
    }

    private void showCapture(Bitmap bitmap) {
        if (isDestroyed() || isFinishing()) return;
        capturing = false;
        if (bitmap == null) {
            message.setText(R.string.camera_capture_failed);
            updateShutter();
            return;
        }
        capture = null;
        provider.unbindAll();
        captured = bitmap;
        photo.setImageBitmap(bitmap);
        showMode(Mode.CONFIRM);
    }

    private void analyzePhoto() {
        var input = captured;
        showMode(Mode.ANALYZING);
        decoder.execute(() -> {
            PhotoClassifier.Match result = null;
            boolean failed = false;
            try {
                if (classifier == null) {
                    long start = SystemClock.elapsedRealtime();
                    classifier = new PhotoClassifier(getAssets());
                    android.util.Log.d("SporaPhoto", "Session ready in " + (SystemClock.elapsedRealtime() - start) + " ms");
                }
                long start = SystemClock.elapsedRealtime();
                result = classifier.classify(input);
                android.util.Log.d("SporaPhoto", "Photo processed in " + (SystemClock.elapsedRealtime() - start) + " ms");
            } catch (java.io.IOException | org.json.JSONException | ai.onnxruntime.OrtException e) {
                android.util.Log.e("SporaPhoto", "Could not classify photo", e);
                failed = true;
            }
            var prediction = result;
            var error = failed;
            runOnUiThread(() -> {
                if (isFinishing() || isDestroyed() || captured != input || mode != Mode.ANALYZING) return;
                match = prediction;
                inferenceFailed = error;
                showMode(Mode.REVIEW);
            });
        });
    }

    private void retake() {
        captured = null;
        match = null;
        photo.setImageDrawable(null);
        showMode(Mode.LIVE);
        bindCamera();
    }

    private void showMode(Mode next) {
        mode = next;
        boolean live = mode == Mode.LIVE;
        preview.setVisibility(live ? View.VISIBLE : View.GONE);
        photo.setVisibility(live ? View.GONE : View.VISIBLE);
        shutter.setVisibility(live ? View.VISIBLE : View.GONE);
        choices.setVisibility(mode == Mode.CONFIRM || mode == Mode.REVIEW ? View.VISIBLE : View.GONE);
        message.setVisibility(mode == Mode.CONFIRM ? View.GONE : View.VISIBLE);
        switch (mode) {
            case LIVE -> {
                heading.setText(R.string.camera_guide_title);
                message.setText(R.string.camera_guide);
            }
            case CONFIRM -> {
                heading.setText(R.string.camera_confirm);
                review.setText(R.string.camera_review_action);
            }
            case ANALYZING -> {
                heading.setText(R.string.camera_analyzing);
                message.setText(R.string.camera_analysis_local);
            }
            case REVIEW -> {
                if (match != null) {
                    heading.setText(getString(R.string.camera_species_guess, match.species()));
                    message.setText(R.string.camera_guess_caution);
                    review.setText(R.string.camera_open_model);
                } else {
                    heading.setText(inferenceFailed ? R.string.camera_analysis_failed : R.string.camera_unknown);
                    message.setText(inferenceFailed ? R.string.camera_analysis_retry : R.string.camera_unknown_tip);
                    review.setText(R.string.camera_open_catalog);
                }
            }
        }
        updateShutter();
    }

    private void updateShutter() {
        boolean ready = mode == Mode.LIVE && capture != null && !capturing
                && preview.getPreviewStreamState().getValue() == PreviewView.StreamState.STREAMING;
        shutter.setEnabled(ready);
        shutter.setAlpha(ready ? 1f : .4f);
    }

    @Override protected void onDestroy() {
        decoder.execute(() -> {
            if (classifier == null) return;
            try { classifier.close(); }
            catch (ai.onnxruntime.OrtException e) { android.util.Log.w("SporaPhoto", "Could not close classifier", e); }
        });
        decoder.shutdown();
        super.onDestroy();
    }
}
