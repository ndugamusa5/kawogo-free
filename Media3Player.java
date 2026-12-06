package org.openmedia.kawogofree;

import android.app.Activity;
import android.graphics.Color;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.Toast;

import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;

/** Native Media3 playback surface embedded over the Kivy activity. */
public final class Media3Player {
    private static ExoPlayer player;
    private static FrameLayout overlay;
    private static Activity host;

    private Media3Player() {}

    public static synchronized void play(Activity activity, String mediaUrl) {
        if (activity == null || mediaUrl == null || mediaUrl.trim().isEmpty()) {
            return;
        }
        activity.runOnUiThread(() -> showPlayer(activity, mediaUrl));
    }

    private static synchronized void showPlayer(Activity activity, String mediaUrl) {
        closeInternal();
        host = activity;
        ViewGroup content = activity.findViewById(android.R.id.content);
        if (content == null) {
            Toast.makeText(activity, "Unable to open video player", Toast.LENGTH_LONG).show();
            return;
        }

        overlay = new FrameLayout(activity);
        overlay.setBackgroundColor(Color.BLACK);
        FrameLayout.LayoutParams full = new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT);

        PlayerView playerView = new PlayerView(activity);
        playerView.setUseController(true);
        playerView.setShowBuffering(PlayerView.SHOW_BUFFERING_WHEN_PLAYING);
        overlay.addView(playerView, full);

        Button closeButton = new Button(activity);
        closeButton.setText("CLOSE");
        closeButton.setTextColor(Color.WHITE);
        closeButton.setBackgroundColor(Color.rgb(150, 25, 42));
        closeButton.setOnClickListener(v -> close());
        FrameLayout.LayoutParams closeParams = new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.TOP | Gravity.END);
        closeParams.setMargins(0, 12, 12, 0);
        overlay.addView(closeButton, closeParams);
        content.addView(overlay, full);

        player = new ExoPlayer.Builder(activity).build();
        playerView.setPlayer(player);
        player.addListener(new Player.Listener() {
            @Override
            public void onPlayerError(PlaybackException error) {
                Toast.makeText(activity,
                        "Playback failed. The source may be unavailable or unsupported.",
                        Toast.LENGTH_LONG).show();
            }
        });
        player.setMediaItem(MediaItem.fromUri(mediaUrl));
        player.prepare();
        player.play();
    }

    public static synchronized void close() {
        if (host != null) {
            host.runOnUiThread(Media3Player::closeInternal);
        } else {
            closeInternal();
        }
    }

    private static synchronized void closeInternal() {
        if (player != null) {
            player.release();
            player = null;
        }
        if (overlay != null && overlay.getParent() instanceof ViewGroup) {
            ((ViewGroup) overlay.getParent()).removeView(overlay);
        }
        overlay = null;
        host = null;
    }
}
