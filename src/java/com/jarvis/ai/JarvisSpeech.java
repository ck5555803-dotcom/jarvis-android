package com.jarvis.ai;

import android.content.Context;
import android.content.Intent;
import android.os.Bundle;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;

import java.util.ArrayList;

/**
 * Jarvis Android SpeechRecognizer helper.
 * RecognitionListener callback Java me rehta hai; Python state/result
 * poll karta hai (koi Java->Python callback dance nahi).
 */
public class JarvisSpeech {

    public static final int STATE_IDLE = 0;
    public static final int STATE_LISTENING = 1;
    public static final int STATE_DONE = 2;
    public static final int STATE_ERROR = 3;

    private static volatile int state = STATE_IDLE;
    private static volatile String result = null;
    private static volatile int errorCode = 0;
    private static SpeechRecognizer recognizer;

    public static synchronized boolean start(Context ctx, String lang) {
        if (ctx == null) {
            return false;
        }
        try {
            destroyInternal();
            result = null;
            errorCode = 0;
            state = STATE_LISTENING;

            recognizer = SpeechRecognizer.createSpeechRecognizer(ctx.getApplicationContext());
            recognizer.setRecognitionListener(new RecognitionListener() {
                @Override
                public void onReadyForSpeech(Bundle params) {
                }

                @Override
                public void onBeginningOfSpeech() {
                }

                @Override
                public void onRmsChanged(float rmsdB) {
                }

                @Override
                public void onBufferReceived(byte[] buffer) {
                }

                @Override
                public void onEndOfSpeech() {
                }

                @Override
                public void onError(int error) {
                    errorCode = error;
                    state = STATE_ERROR;
                }

                @Override
                public void onResults(Bundle results) {
                    ArrayList<String> matches =
                            results.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
                    if (matches != null && !matches.isEmpty()) {
                        result = matches.get(0);
                    } else {
                        result = "";
                    }
                    state = STATE_DONE;
                }

                @Override
                public void onPartialResults(Bundle partialResults) {
                }

                @Override
                public void onEvent(int eventType, Bundle params) {
                }
            });

            Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,
                    RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE,
                    (lang == null || lang.isEmpty()) ? "hi-IN" : lang);
            intent.putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS, false);
            intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 1);
            intent.putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS, 1500);
            recognizer.startListening(intent);
            return true;
        } catch (Exception e) {
            state = STATE_ERROR;
            return false;
        }
    }

    public static synchronized int getState() {
        return state;
    }

    public static synchronized String pollResult() {
        return (state == STATE_DONE) ? result : null;
    }

    public static synchronized int getErrorCode() {
        return errorCode;
    }

    public static synchronized void cancel() {
        try {
            if (recognizer != null) {
                recognizer.cancel();
            }
        } catch (Exception ignored) {
        }
        state = STATE_IDLE;
    }

    public static synchronized void destroy() {
        destroyInternal();
        state = STATE_IDLE;
        result = null;
    }

    private static void destroyInternal() {
        try {
            if (recognizer != null) {
                recognizer.destroy();
                recognizer = null;
            }
        } catch (Exception ignored) {
        }
    }
}
