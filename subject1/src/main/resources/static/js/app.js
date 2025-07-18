document.addEventListener('DOMContentLoaded', function() {
    // 자동 새로고침 (5분마다)
    setInterval(function() {
        location.reload();
    }, 300000);

    // 현재 시간 표시
    updateCurrentTime();
    setInterval(updateCurrentTime, 1000);
});

function updateCurrentTime() {
    const now = new Date();
    const timeString = now.toLocaleString('ko-KR');

    let timeElement = document.getElementById('current-time');
    if (!timeElement) {
        timeElement = document.createElement('div');
        timeElement.id = 'current-time';
        timeElement.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: rgba(0,0,0,0.8);
            color: white;
            padding: 10px 15px;
            border-radius: 5px;
            font-size: 14px;
        `;
        document.body.appendChild(timeElement);
    }

    timeElement.textContent = `현재 시간: ${timeString}`;
}
