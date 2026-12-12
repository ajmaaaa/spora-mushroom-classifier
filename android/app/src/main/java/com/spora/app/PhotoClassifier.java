package com.spora.app;

import android.content.res.AssetManager;
import android.graphics.Bitmap;

import org.json.JSONException;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.FloatBuffer;
import java.nio.charset.StandardCharsets;

import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtException;
import ai.onnxruntime.OrtSession;

/** Used only on the camera worker thread. */
final class PhotoClassifier implements AutoCloseable {
    private static final int SIDE = 224;
    private static final int PIXELS = SIDE * SIDE;
    private static final float[] MEANS = {.485f, .456f, .406f};
    private static final float[] SCALES = {.229f, .224f, .225f};
    private final OrtEnvironment environment = OrtEnvironment.getEnvironment();
    private final OrtSession session;
    private final String[] classes;
    private final double threshold;
    private final double margin;

    record Match(String species, float score) {}

    PhotoClassifier(AssetManager assets) throws IOException, JSONException, OrtException {
        var config = new JSONObject(new String(load(assets, "config.json"), StandardCharsets.UTF_8));
        var names = config.getJSONArray("classes");
        classes = new String[names.length()];
        for (int i = 0; i < classes.length; i++) classes[i] = names.getString(i);
        threshold = config.getDouble("threshold");
        margin = config.getDouble("margin");
        try (var options = new OrtSession.SessionOptions()) {
            options.setIntraOpNumThreads(2);
            options.setInterOpNumThreads(1);
            session = environment.createSession(load(assets, "classifier.onnx"), options);
        }
    }

    private static byte[] load(AssetManager assets, String filename) throws IOException {
        try (var in = assets.open("shared/photo/" + filename); var out = new ByteArrayOutputStream()) {
            var chunk = new byte[32768];
            int length;
            while ((length = in.read(chunk)) != -1) out.write(chunk, 0, length);
            return out.toByteArray();
        }
    }

    Match classify(Bitmap image) throws OrtException {
        var resized = Bitmap.createScaledBitmap(image, SIDE, SIDE, true);
        var pixels = new int[PIXELS];
        resized.getPixels(pixels, 0, SIDE, 0, 0, SIDE, SIDE);
        if (resized != image) resized.recycle();
        var channels = new float[PIXELS * 3];
        for (int i = 0; i < PIXELS; i++) {
            int argb = pixels[i];
            for (int c = 0; c < 3; c++) {
                float value = ((argb >> (16 - c * 8)) & 255) / 255f;
                channels[c * PIXELS + i] = (value - MEANS[c]) / SCALES[c];
            }
        }
        try (var tensor = OnnxTensor.createTensor(environment, FloatBuffer.wrap(channels), new long[]{1, 3, SIDE, SIDE});
             var result = session.run(java.util.Map.of("input", tensor))) {
            var scores = ((float[][]) result.get(0).getValue())[0];
            int best = 0;
            float next = 0;
            for (int i = 1; i < scores.length; i++) {
                if (scores[i] > scores[best]) { next = scores[best]; best = i; }
                else if (scores[i] > next) { next = scores[i]; }
            }
            return scores[best] >= threshold && scores[best] - next >= margin ? new Match(classes[best], scores[best]) : null;
        }
    }

    @Override public void close() throws OrtException { session.close(); }
}
