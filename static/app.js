var ytPlayer = null;
var ytReady = false;
var pendingVideoId = null;
var audioActivated = false;

var currentSongId = null;
var currentRowId = null;
var songStartTime = null;
var pendingSongData = null;

var moodEmojis = {
    'happy': '😄', 'sad': '😢', 'angry': '😠',
    'surprise': '😲', 'fear': '😨', 'disgust': '🤢', 'neutral': '😐'
};

var socket = io();

document.getElementById('activateOverlay').addEventListener('click', function() {
    audioActivated = true;
    this.style.display = 'none';
    var tag = document.createElement('script');
    tag.src = "https://www.youtube.com/iframe_api";
    document.head.appendChild(tag);
});

function onYouTubeIframeAPIReady() {
    ytPlayer = new YT.Player('yt-player', {
        height: '100%',
        width: '100%',
        playerVars: {
            'autoplay': 1,
            'controls': 1,
            'modestbranding': 1,
            'rel': 0,
            'playsinline': 1
        },
        events: {
            'onReady': onPlayerReady,
            'onStateChange': onPlayerStateChange
        }
    });
}

function onPlayerReady(event) {
    ytReady = true;
    if (pendingVideoId) {
        loadAndPlay(pendingVideoId);
        pendingVideoId = null;
    }
    if (pendingSongData) {
        loadAndPlay(pendingSongData.video_id);
        pendingSongData = null;
    }
}

function onPlayerStateChange(event) {
    if (event.data === 0) {
        socket.emit('song_ended');
    }
}

function loadAndPlay(videoId) {
    currentSongId = videoId;
    if (ytReady && ytPlayer) {
        ytPlayer.loadVideoById(videoId);
        ytPlayer.setVolume(0);
        var vol = 0;
        var fadeInterval = setInterval(function() {
            vol += 2;
            if (vol >= 100) { vol = 100; clearInterval(fadeInterval); }
            ytPlayer.setVolume(vol);
        }, 40);
    } else {
        pendingVideoId = videoId;
    }
}

function fadeOutThenPlay(newVideoId) {
    if (!ytReady || !ytPlayer) { loadAndPlay(newVideoId); return; }

    if (currentRowId && songStartTime) {
        var listenDur = (Date.now() - songStartTime) / 1000;
        socket.emit('listen_duration', { row_id: currentRowId, duration: listenDur });
    }

    var vol = ytPlayer.getVolume();
    var fadeInterval = setInterval(function() {
        vol -= 4;
        if (vol <= 0) { vol = 0; clearInterval(fadeInterval); loadAndPlay(newVideoId); }
        ytPlayer.setVolume(vol);
    }, 40);
}

socket.on('connect', function() {
    console.log('WS connected');
});

socket.on('disconnect', function() {
    console.log('WS disconnected');
});

socket.on('mood_update', function(data) {
    if (!data.mood) return;
    document.getElementById('moodEmoji').textContent = moodEmojis[data.mood.toLowerCase()] || '❓';
    document.getElementById('moodLabel').textContent = data.mood.toLowerCase();
});

socket.on('play_song', function(data) {
    currentRowId = data.row_id;
    songStartTime = Date.now();

    document.getElementById('moodEmoji').textContent = moodEmojis[data.mood.toLowerCase()] || '❓';
    document.getElementById('moodLabel').textContent = data.mood.toLowerCase();
    document.getElementById('songTitle').textContent = data.title;
    document.getElementById('songArtist').textContent = data.artists;
    document.getElementById('playerCard').style.display = 'block';
    document.getElementById('waitingState').style.display = 'none';

    document.getElementById('btnLike').classList.remove('active');
    document.getElementById('btnDislike').classList.remove('active');

    var playsEl = document.getElementById('statPlays');
    playsEl.textContent = parseInt(playsEl.textContent) + 1;

    if (!audioActivated) {
        pendingSongData = data;
        return;
    }

    if (currentSongId && ytReady) {
        fadeOutThenPlay(data.video_id);
    } else {
        loadAndPlay(data.video_id);
    }
});

socket.on('stats_update', function(data) {
    document.getElementById('statPlays').textContent = data.total_plays;
    document.getElementById('statLikes').textContent = data.liked;
    document.getElementById('statDislikes').textContent = data.disliked;
});

function sendFeedback(rating) {
    if (!currentRowId) return;
    var listenDur = songStartTime ? (Date.now() - songStartTime) / 1000 : 0;
    socket.emit('feedback', { row_id: currentRowId, rating: rating, duration: listenDur });

    if (rating === 1) {
        document.getElementById('btnLike').classList.add('active');
        document.getElementById('btnDislike').classList.remove('active');
    } else {
        document.getElementById('btnDislike').classList.add('active');
        document.getElementById('btnLike').classList.remove('active');
    }
}
