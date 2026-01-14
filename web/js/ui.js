// UI Enhancements: image-track carousel and custom cursor + preview control
document.addEventListener('DOMContentLoaded', () => {
  // Image track carousel
  const track = document.getElementById('image-track');
  if (track) {
    track.dataset.mouseDownAt = '0';
    track.dataset.prevPercentage = '0';
    track.dataset.percentage = '0';

    const handleOnDown = e => track.dataset.mouseDownAt = e.clientX;
    const handleOnUp = () => { track.dataset.mouseDownAt = '0'; track.dataset.prevPercentage = track.dataset.percentage; };
    const handleOnMove = e => {
      if (track.dataset.mouseDownAt === '0') return;
      const mouseDelta = parseFloat(track.dataset.mouseDownAt) - e.clientX;
      const maxDelta = window.innerWidth / 2;
      const percentage = (mouseDelta / maxDelta) * -100;
      const nextPercentageUnconstrained = parseFloat(track.dataset.prevPercentage || '0') + percentage;
      const nextPercentage = Math.max(Math.min(nextPercentageUnconstrained, 0), -100);
      track.dataset.percentage = nextPercentage;
      track.animate({ transform: `translate(${nextPercentage}%, -50%)` }, { duration: 1200, fill: 'forwards' });
      for (const image of track.getElementsByClassName('image')) {
        image.animate({ objectPosition: `${100 + nextPercentage}% center` }, { duration: 1200, fill: 'forwards' });
      }
    };

    window.onmousedown = e => handleOnDown(e);
    window.ontouchstart = e => handleOnDown(e.touches[0]);
    window.onmouseup = e => handleOnUp(e);
    window.ontouchend = e => handleOnUp(e.touches[0]);
    window.onmousemove = e => handleOnMove(e);
    window.ontouchmove = e => handleOnMove(e.touches[0]);
  }

  // Cursor
  const cursor = document.createElement('div');
  cursor.setAttribute('id', 'cursor');
  document.body.appendChild(cursor);
  window.addEventListener('mousemove', e => {
    cursor.style.left = `${e.clientX}px`;
    cursor.style.top = `${e.clientY}px`;
  });
  // enlarge cursor on interactive elements
  const hoverTargets = ['a', 'button', '.meta-link', '.btn-play', '.btn-download', '.image'];
  const addHover = el => {
    el.addEventListener('mouseenter', () => cursor.classList.add('interactive-hover'));
    el.addEventListener('mouseleave', () => cursor.classList.remove('interactive-hover'));
  };
  hoverTargets.forEach(sel => document.querySelectorAll(sel).forEach(addHover));

  // Video vs canvas preview handling
  const heroVideo = document.getElementById('hero-video');
  const previewCanvas = document.getElementById('gameCanvas');
  if (heroVideo) {
    // if video can play, ensure canvas stays hidden; otherwise fall back to canvas
    heroVideo.addEventListener('canplay', () => {
      if (previewCanvas) previewCanvas.style.display = 'none';
      heroVideo.style.display = 'block';
    });
    heroVideo.addEventListener('error', () => {
      // fallback to canvas
      if (previewCanvas) previewCanvas.style.display = 'block';
      heroVideo.style.display = 'none';
    });
  }

  if (previewCanvas && previewCanvas.getContext) {
    const ctx = previewCanvas.getContext('2d');
    let running = false;
    let x = 50; let dir = 1; let score = 0;
    const w = previewCanvas.width; const h = previewCanvas.height;
    function frame() {
      if (!running) return;
      ctx.clearRect(0,0,w,h);
      // sky
      ctx.fillStyle = '#87CEEB'; ctx.fillRect(0,0,w,h);
      // ground
      ctx.fillStyle = '#8B7355'; ctx.fillRect(0,h-50,w,50);
      // simple dino (square)
      ctx.fillStyle = '#228B22'; ctx.fillRect(x, h-100, 40, 50);
      x += dir * 2;
      if (x > 200 || x < 20) dir *= -1; score += 1;
      // score
      ctx.fillStyle = '#000'; ctx.font = '16px Arial'; ctx.textAlign = 'left'; ctx.fillText(`Preview Score: ${score}`, 10, 20);
      requestAnimationFrame(frame);
    }
    // play/pause control
    const previewBtn = document.getElementById('preview-toggle');
    if (previewBtn) {
      previewBtn.addEventListener('click', () => {
        running = !running;
        previewBtn.setAttribute('aria-pressed', String(running));
        previewBtn.textContent = running ? '⏸️ Pause Preview' : '▶️ Play Preview';
        if (running) requestAnimationFrame(frame);
      });
    }
  }
});
