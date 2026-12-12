package com.jarvis.ai;

import android.content.Context;
import android.os.Bundle;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;

import java.util.Locale;

/**
 * Jarvis Android TTS helper.
 * TextToSpeech ko OnInitListener callback chahiye isliye ye chhota Java
 * helper hai; baaki saara logic Python me hai. Koi pyttsx3/pygame nahi.
 */
public class JarvisTTS implements TextToSpeech.OnInitListener {

    private static TextToSpeech engine;
    private static volatile boolean ready = false;
    private static volatile boolean speaking = false;

    public static synchronized void init(Context ctx) {
        if (engine != null || ctx == null) {
            return;
        }
        try {
            engine = new TextToSpeech(ctx.getApplicationContext(), new JarvisTTS());
        } catch (Exception e) {
            engine = null;
            ready = false;
        }
    }

    @Override
    public void onInit(int status) {
        ready = (status == TextToSpeech.SUCCESS);
        if (engine != null) {
            engine.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                @Override
                public void onStart(String utteranceId) {
                    speaking = true;
                }

                @Override
                public void onDone(String utteranceId) {
                    speaking = false;
                }

                @Override
                @SuppressWarnings("deprecation")
                public void onError(String utteranceId) {
                    speaking = false;
                }
            });
        }
    }

    public static synchronized boolean speak(String text, float rate, float pitch, String lang) {
        if (engine == null || !ready || text == null || text.isEmpty()) {
            return false;
        }
        try {
            engine.setSpeechRate(rate);
            engine.setSpeechPitch(pitch);
            if (lang != null && !lang.isEmpty() && !lang.equals("default")) {
                String[] parts = lang.split("-");
                if (parts.length >= 2) {
                    engine.setLanguage(new Locale(parts[0], parts[1]));
                } else {
                    engine.setLanguage(new Locale(parts[0]));
                }
            }
            speaking = true;
            int result = engine.speak(text, TextToSpeech.QUEUE_FLUSH, (Bundle) null,
                    "jarvis-" + System.currentTimeMillis());
            if (result != TextToSpeech.SUCCESS) {
                speaking = false;
                return false;
            }
            return true;
        } catch (Exception e) {
            speaking = false;
            return false;
        }
    }

    public static synchronized void stop() {
        try {
            if (engine != null) {
                engine.stop();
            }
        } catch (Exception ignored) {
        }
        speaking = false;
    }

    public static synchronized boolean isSpeaking() {
        return speaking;
    }

    public static synchronized boolean isReady() {
        return ready;
    }

    public static synchronized void shutdown() {
        try {
            if (engine != null) {
                engine.stop();
                engine.shutdown();
            }
        } catch (Exception ignored) {
        }
        engine = null;
        ready = false;
        speaking = false;
    }
}
