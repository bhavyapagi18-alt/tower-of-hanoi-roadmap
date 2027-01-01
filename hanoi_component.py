"""
hanoi_component.py - High-Fidelity 3D Interactive Canvas & Animation Component
-----------------------------------------------------------------------------
Generates modern, 60fps hardware-accelerated animated visualizer for Tower of Hanoi.
Features:
  - Realistic 3D wooden base & cylindrical golden pegs (matching academic visual reference)
  - Glossy, rounded, 3D specular highlighted disks with vibrant hues
  - 3-Phase Smooth Physical Animation: LIFT UP -> GLIDE HORIZONTALLY -> DROP DOWN
  - Auto-play with play/pause, step-forward, step-backward, speed control
  - Full Interactive Play Mode: Click to pick up disk (disk floats with glow), click peg to drop
  - Strict rule validation with shake-and-return animation on illegal placement
  - Real-time move counter vs optimal 2^n - 1, undo move, reset, and celebration confetti
  - Zero Markdown formatting leaks (runs inside sandboxed HTML component)
"""

import json
from typing import List, Tuple, Dict, Any


def get_hanoi_interactive_html(
    n_disks: int,
    mode: str = "solve",  # "solve" or "play"
    auto_moves: List[Tuple[int, str, str]] = None,
    optimal_moves: int = 7
) -> str:
    """
    Returns standalone, fully self-contained HTML/CSS/JS string for the interactive visualizer.
    """
    if auto_moves is None:
        auto_moves = []

    moves_json = json.dumps(auto_moves)

    # Disk color palette: realistic glossy 3D gradients matching user reference
    disk_colors_json = json.dumps([{"bg": f"linear-gradient(180deg, {light}, {base})", "border": base, "shadow": "rgba(0,0,0,0.28)"} for light, base in [("#8dbfe4", "#3e78a7"), ("#b3a5db", "#7565a8"), ("#80c6bd", "#408e87"), ("#e6a898", "#b96e66"), ("#dfc18a", "#a3824c"), ("#91b9c0", "#527e89"), ("#d7a2b2", "#a3647c"), ("#a2c8a5", "#5e9072")]])
    html_code = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
        user-select: none;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    }}

    body {{
        background: transparent;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-start;
        width: 100%;
        overflow: hidden;
        padding: 10px 12px;
    }}

    /* Main Realistic Stage Container */
    .hanoi-container {{
        width: 100%;
        max-width: 860px;
        background: linear-gradient(180deg, #b8c7ff 0%, #cdd9ff 35%, #e2e8ff 70%, #fef3c7 100%);
        border: 2px solid rgba(255, 255, 255, 0.6);
        border-radius: 18px;
        box-shadow: 0 16px 36px rgba(0, 0, 0, 0.25), inset 0 2px 8px rgba(255, 255, 255, 0.8);
        position: relative;
        overflow: hidden;
        display: flex;
        flex-direction: column;
    }}

    /* Top HUD / Info Ribbon */
    .stage-hud {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 18px;
        background: rgba(255, 255, 255, 0.55);
        backdrop-filter: blur(10px);
        border-bottom: 1px solid rgba(255, 255, 255, 0.7);
        z-index: 20;
    }}

    .hud-title {{
        font-weight: 800;
        font-size: 0.95rem;
        color: #1e293b;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        display: flex;
        align-items: center;
        gap: 8px;
    }}

    .hud-stat {{
        display: flex;
        gap: 16px;
        font-size: 0.88rem;
        font-weight: 700;
        color: #334155;
    }}

    .badge-pill {{
        background: #ffffff;
        padding: 4px 12px;
        border-radius: 20px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
        border: 1px solid rgba(0, 0, 0, 0.06);
    }}
    .badge-optimal {{
        color: #059669;
    }}
    .badge-user {{
        color: #4f46e5;
    }}

    /* Peg Stage Arena */
    .pegs-arena {{
        position: relative;
        width: 100%;
        height: 290px;
        display: flex;
        justify-content: space-around;
        align-items: flex-end;
        padding-bottom: 34px; /* Space for wooden base */
    }}

    /* 3D Realistic Wooden Table Base */
    .wooden-table {{
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        height: 38px;
        background: linear-gradient(180deg, #d97706 0%, #b45309 35%, #78350f 100%);
        border-top: 3px solid #fbbf24;
        box-shadow: 0 -4px 12px rgba(0, 0, 0, 0.25), inset 0 2px 4px rgba(255, 255, 255, 0.3);
        z-index: 5;
    }}

    /* Interactive Peg Click Area */
    .peg-zone {{
        width: 30%;
        height: 270px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: flex-end;
        position: relative;
        cursor: pointer;
        z-index: 2; /* Low z-index so poles are BEHIND disks! */
        transition: background 0.2s ease;
        border-radius: 12px 12px 0 0;
    }}
    .peg-zone:hover {{
        background: rgba(255, 255, 255, 0.15);
    }}
    .peg-zone.selected-source {{
        background: rgba(79, 70, 229, 0.18);
        box-shadow: 0 0 0 2px #6366f1;
    }}

    /* 3D Cylindrical Golden / Wooden Pole */
    .peg-pole {{
        position: absolute;
        bottom: 0;
        width: 14px;
        height: 215px;
        background: linear-gradient(90deg, #d97706 0%, #fbbf24 35%, #fef08a 50%, #d97706 85%, #92400e 100%);
        border-radius: 7px 7px 0 0;
        box-shadow: 2px 2px 8px rgba(0, 0, 0, 0.25);
        z-index: 2; /* BEHIND disks */
    }}
    /* Top rounded cap on pole */
    .peg-pole::after {{
        content: '';
        position: absolute;
        top: -4px;
        left: 0;
        width: 14px;
        height: 7px;
        background: #fef08a;
        border-radius: 50%;
        box-shadow: inset 0 1px 2px rgba(0,0,0,0.2);
    }}

    /* Peg Name Label */
    .peg-title {{
        position: absolute;
        bottom: -28px;
        font-weight: 800;
        font-size: 0.82rem;
        color: #ffffff;
        text-shadow: 0 1px 3px rgba(0,0,0,0.6);
        z-index: 15;
        letter-spacing: 0.05em;
    }}

    /* 3D Realistic Rounded Disk Item */
    .disk {{
        position: absolute;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #ffffff;
        font-weight: 800;
        font-size: 0.78rem;
        text-shadow: 0 1px 2px rgba(0,0,0,0.6);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3), inset 0 3px 4px rgba(255, 255, 255, 0.6), inset 0 -3px 4px rgba(0, 0, 0, 0.4);
        z-index: 10; /* IN FRONT OF the poles! */
        transition: transform 0.35s cubic-bezier(0.25, 1, 0.5, 1), top 0.35s ease, left 0.35s ease, opacity 0.2s ease;
        border: 1px solid rgba(0,0,0,0.2);
    }}

    /* Floating Lifted State for selected top disk */
    .disk.lifted {{
        transform: translateY(-20px) scale(1.04);
        box-shadow: 0 14px 24px rgba(0, 0, 0, 0.35), 0 0 16px rgba(255, 255, 255, 0.8), inset 0 3px 4px rgba(255, 255, 255, 0.7);
        z-index: 25; /* Always on top when floating */
    }}

    /* Illegal Move Shake Animation */
    @keyframes illegalShake {{
        0% {{ transform: translateY(-25px) translateX(0); }}
        20% {{ transform: translateY(-25px) translateX(-12px); }}
        40% {{ transform: translateY(-25px) translateX(12px); }}
        60% {{ transform: translateY(-25px) translateX(-8px); }}
        80% {{ transform: translateY(-25px) translateX(8px); }}
        100% {{ transform: translateY(0) translateX(0); }}
    }}
    .disk.shake {{
        animation: illegalShake 0.45s ease-in-out;
    }}

    /* Interactive Control Bar */
    .controls-bar {{
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 12px;
        padding: 12px 16px;
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(10px);
        border-top: 1px solid rgba(255, 255, 255, 0.8);
        flex-wrap: wrap;
    }}

    .ctrl-btn {{
        background: #ffffff;
        color: #1e293b;
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 7px 14px;
        font-weight: 700;
        font-size: 0.82rem;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 6px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.06);
        transition: all 0.15s ease;
    }}
    .ctrl-btn:hover {{
        background: #f8fafc;
        border-color: #6366f1;
        color: #4f46e5;
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }}
    .ctrl-btn:active {{
        transform: translateY(0);
    }}
    .ctrl-btn.primary {{
        background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
        color: #ffffff;
        border: none;
    }}
    .ctrl-btn.primary:hover {{
        background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%);
        color: #ffffff;
    }}

    /* Slider / Speed control */
    .slider-group {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.78rem;
        font-weight: 700;
        color: #475569;
        margin-left: 8px;
    }}
    .speed-slider {{
        accent-color: #6366f1;
        cursor: pointer;
        width: 90px;
    }}

    /* Notification / Toast Banner */
    .alert-banner {{
        display: none;
        padding: 6px 14px;
        border-radius: 6px;
        font-size: 0.82rem;
        font-weight: 700;
        margin-top: 6px;
        text-align: center;
        animation: fadeIn 0.2s ease;
    }}
    .alert-banner.error {{
        display: block;
        background: #fef2f2;
        color: #dc2626;
        border: 1px solid #fecaca;
    }}
    .alert-banner.success {{
        display: block;
        background: #f0fdf4;
        color: #16a34a;
        border: 1px solid #bbf7d0;
    }}

    /* Victory Confetti / Banner Overlay */
    .victory-overlay {{
        display: none;
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(15, 23, 42, 0.65);
        backdrop-filter: blur(4px);
        z-index: 50;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        color: #ffffff;
        text-align: center;
        padding: 20px;
    }}
    .victory-overlay.active {{
        display: flex;
    }}
    .victory-card {{
        background: #ffffff;
        color: #0f172a;
        padding: 24px 32px;
        border-radius: 16px;
        box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        animation: popIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    }}
    @keyframes popIn {{
        0% {{ transform: scale(0.8); opacity: 0; }}
        100% {{ transform: scale(1); opacity: 1; }}
    }}
.hanoi-container {{ background: linear-gradient(180deg, #1b2b42, #152238); border: 1px solid #3b5069; box-shadow: 0 12px 28px rgba(0,0,0,.24); }}
.stage-hud, .controls-bar {{ background: #1b2a3d; border-color: #3b5069; }}
.hud-title, .hud-stat, .slider-group {{ color: #e2e8f0; }}
.hud-title span:last-child {{ color: #a3b4c9 !important; }}
.badge-pill {{ background: #24364d; border: 1px solid #465b73; box-shadow: none; }}
.badge-pill b {{ color: #b8c4ff !important; }}
.badge-optimal {{ color: #6ee7b7; }} .badge-user {{ color: #b8c4ff; }}
.ctrl-btn {{ background: #24364d; color: #e2e8f0; border-color: #50657e; box-shadow: none; }}
.ctrl-btn:hover {{ background: #334b67; color: #ffffff; border-color: #8fa9ca; }}
.victory-card {{ background: #24364d; color: #f1f5f9; border: 1px solid #50657e; }}
</style>
</head>
<body>

<div class="hanoi-container">
    <!-- Top HUD / Stats Bar -->
    <div class="stage-hud">
        <div class="hud-title">
            <span>🗼 Tower of Hanoi</span>
            <span style="font-size: 0.75rem; color: #64748b; font-weight: 600;">(N = {n_disks} Disks)</span>
        </div>
        <div class="hud-stat">
            <div class="badge-pill">Mode: <b style="color: #6366f1;">{'PLAY (Interactive)' if mode == 'play' else 'SOLVER (Automated)'}</b></div>
            <div class="badge-pill">Moves: <span id="statMoves" class="badge-user">0</span> / <span class="badge-optimal">{optimal_moves} Optimal</span></div>
            <div class="badge-pill" id="statBinaryContainer" style="{'display:none;' if mode == 'play' else ''}">
                k: <span id="statK" style="font-family: monospace;">0</span> | LSB Disk: <span id="statLsbDisk" style="color:#d946ef; font-weight:800;">-</span>
            </div>
        </div>
    </div>

    <!-- Arena Stage with 3 Pegs & Disks -->
    <div class="pegs-arena" id="arena">
        <!-- Wooden Base -->
        <div class="wooden-table"></div>

        <!-- Peg A (Source) -->
        <div class="peg-zone" id="pegA" onclick="handlePegClick('A')">
            <div class="peg-pole"></div>
            <div class="peg-title">PEG A (Source)</div>
        </div>

        <!-- Peg B (Auxiliary) -->
        <div class="peg-zone" id="pegB" onclick="handlePegClick('B')">
            <div class="peg-pole"></div>
            <div class="peg-title">PEG B (Auxiliary)</div>
        </div>

        <!-- Peg C (Target) -->
        <div class="peg-zone" id="pegC" onclick="handlePegClick('C')">
            <div class="peg-pole"></div>
            <div class="peg-title">PEG C (Target)</div>
        </div>

        <!-- Disks will be dynamically positioned absolute elements inside arena -->
    </div>

    <!-- Interactive Alert / Toast message -->
    <div id="alertMsg" class="alert-banner"></div>

    <!-- Control Buttons Panel -->
    <div class="controls-bar">
        {"<!-- Solver Mode Controls -->" if mode == "solve" else ""}
        {'<button class="ctrl-btn" onclick="stepStart()">⏮️ Start</button>' if mode == "solve" else ''}
        {'<button class="ctrl-btn" onclick="stepPrev()">◀️ Step Prev</button>' if mode == "solve" else ''}
        {'<button id="btnAutoPlay" class="ctrl-btn primary" onclick="toggleAutoPlay()">▶️ Auto Play</button>' if mode == "solve" else ''}
        {'<button class="ctrl-btn" onclick="stepNext()">Step Next ▶️</button>' if mode == "solve" else ''}
        {'<button class="ctrl-btn" onclick="stepEnd()">⏭️ End</button>' if mode == "solve" else ''}

        {"<!-- Play Mode Controls -->" if mode == "play" else ""}
        {'<button class="ctrl-btn" onclick="undoMove()">↩️ Undo Move</button>' if mode == "play" else ''}
        {'<button class="ctrl-btn primary" onclick="resetGame()">🔄 Reset Game</button>' if mode == "play" else ''}
        {'<button class="ctrl-btn" onclick="showOptimalHint()">💡 Optimal Hint</button>' if mode == "play" else ''}

        <div class="slider-group">
            <span>Speed:</span>
            <input type="range" class="speed-slider" id="speedSlider" min="150" max="1200" value="500" step="50">
            <span id="speedVal">0.5s</span>
        </div>
    </div>

    <!-- Victory Overlay -->
    <div class="victory-overlay" id="victoryOverlay">
        <div class="victory-card">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">🎉🏆🎉</div>
            <h2 style="font-size: 1.4rem; color: #1e293b; margin-bottom: 6px;">PUZZLE SOLVED!</h2>
            <p style="color: #64748b; font-size: 0.95rem; margin-bottom: 16px;">
                You transferred all {n_disks} disks to Peg C in <b id="finalMoves" style="color:#4f46e5;"></b> moves!
                <br>(Optimal moves: <b>{optimal_moves}</b>)
            </p>
            <button class="ctrl-btn primary" style="margin: 0 auto;" onclick="resetGame()">Play Again 🔄</button>
        </div>
    </div>
</div>

<script>
    // Configuration & Data
    const N_DISKS = {n_disks};
    const MODE = "{mode}";
    const OPTIMAL_MOVES = {optimal_moves};
    const AUTO_MOVES = {moves_json};
    const DISK_PALETTE = {disk_colors_json};

    // Peg Stacks: Array of disk numbers (bottom to top, top disk is at index length-1)
    let pegs = {{
        'A': [],
        'B': [],
        'C': []
    }};

    // DOM disk elements map: diskNum -> HTMLElement
    const diskElements = {{}};

    // State tracking
    let currentStep = 0;
    let isPlaying = false;
    let playTimer = null;
    let selectedPeg = null; // For manual play mode
    let moveHistory = [];   // For undo in play mode
    let animSpeedMs = 500;  // Default animation duration

    const arena = document.getElementById('arena');
    const pegElements = {{
        'A': document.getElementById('pegA'),
        'B': document.getElementById('pegB'),
        'C': document.getElementById('pegC')
    }};

    // Initialize Disks & Stage
    function initGame() {{
        // Clear existing disks from arena
        Object.values(diskElements).forEach(el => el.remove());
        pegs['A'] = [];
        pegs['B'] = [];
        pegs['C'] = [];
        moveHistory = [];
        selectedPeg = null;
        currentStep = 0;
        stopAutoPlay();

        // Populate Peg A with disks from N_DISKS down to 1
        for (let d = N_DISKS; d >= 1; d--) {{
            pegs['A'].push(d);
        }}

        // Create DOM disk elements
        for (let d = 1; d <= N_DISKS; d++) {{
            const el = document.createElement('div');
            el.className = 'disk';
            el.id = 'disk_' + d;
            el.innerText = d;

            // 3D Style from palette
            const color = DISK_PALETTE[(d - 1) % DISK_PALETTE.length];
            el.style.background = color.bg;
            el.style.borderColor = color.border;
            el.style.boxShadow = `0 4px 8px rgba(0, 0, 0, 0.28), 0 2px 10px ${{color.shadow}}, inset 0 3px 4px rgba(255, 255, 255, 0.55), inset 0 -3px 4px rgba(0, 0, 0, 0.35)`;

            arena.appendChild(el);
            diskElements[d] = el;
        }}

        updateDiskDimensions();
        updateDiskPositions(false);
        updateHUD();
        hideAlert();
        document.getElementById('victoryOverlay').classList.remove('active');
    }}

    // Dynamic Sizing: Disks strictly fit inside their peg column so they NEVER collide with other poles!
    function updateDiskDimensions() {{
        const arenaRect = arena.getBoundingClientRect();
        const arenaWidth = arenaRect.width > 0 ? arenaRect.width : 780;
        // Each peg zone takes ~28% of the arena width
        const pegZoneWidth = arenaWidth * 0.28;

        // Largest disk is 82% of ONE peg zone (never touches adjacent poles!)
        // Smallest disk is 26% of ONE peg zone
        const minW = Math.max(40, pegZoneWidth * 0.26);
        const maxW = Math.min(195, pegZoneWidth * 0.82);

        // Responsive disk height so up to 8 disks fit cleanly on the 215px pole
        const diskHeight = N_DISKS > 6 ? 19 : (N_DISKS > 4 ? 22 : 25);

        for (let d = 1; d <= N_DISKS; d++) {{
            const el = diskElements[d];
            if (el) {{
                const diskW = minW + ((d - 1) / Math.max(N_DISKS - 1, 1)) * (maxW - minW);
                el.style.width = Math.round(diskW) + 'px';
                el.style.height = diskHeight + 'px';
                el.style.borderRadius = Math.round(diskHeight / 2) + 'px';
                el.style.fontSize = diskHeight < 21 ? '0.72rem' : '0.8rem';
            }}
        }}
    }}

    // Calculate (x, y) coordinates of every disk based on its peg and stack depth
    function getDiskTargetCoords(peg, stackIndex) {{
        const pegEl = pegElements[peg];
        const arenaRect = arena.getBoundingClientRect();
        const pegRect = pegEl.getBoundingClientRect();

        // Center X relative to arena
        const centerX = (pegRect.left - arenaRect.left) + (pegRect.width / 2);

        // Bottom Y: wooden base is at bottom 34px
        const diskHeight = N_DISKS > 6 ? 19 : (N_DISKS > 4 ? 22 : 25);
        const gap = 2;
        const bottomOffset = 34 + (stackIndex * (diskHeight + gap));
        const topY = arenaRect.height - bottomOffset - diskHeight;

        return {{ centerX, topY }};
    }}

    // Render all disks to their target positions
    function updateDiskPositions(animate = true) {{
        updateDiskDimensions();
        ['A', 'B', 'C'].forEach(peg => {{
            pegs[peg].forEach((diskNum, stackIndex) => {{
                const el = diskElements[diskNum];
                if (!el) return;
                const {{ centerX, topY }} = getDiskTargetCoords(peg, stackIndex);

                // Width of the disk
                const diskWidth = el.offsetWidth;
                const leftX = centerX - (diskWidth / 2);

                if (animate) {{
                    el.style.transition = `left ${{animSpeedMs * 0.4}}ms ease, top ${{animSpeedMs * 0.4}}ms cubic-bezier(0.25, 1, 0.5, 1), transform 0.25s ease`;
                }} else {{
                    el.style.transition = 'none';
                }}

                el.style.left = leftX + 'px';
                el.style.top = topY + 'px';
            }});
        }});
    }}

    // 3-Phase Smooth Animation: LIFT -> GLIDE -> DROP
    function animateMove(diskNum, fromPeg, toPeg, onComplete) {{
        const el = diskElements[diskNum];
        const targetStackIndex = pegs[toPeg].length; // New position index
        const {{ centerX: targetCenterX, topY: targetTopY }} = getDiskTargetCoords(toPeg, targetStackIndex);
        const diskWidth = el.offsetWidth;
        const targetLeftX = targetCenterX - (diskWidth / 2);

        // Phase 1: Lift up above the poles
        // Arena is 290px high. Pole base is 34px, pole height 215px -> top of pole is 290-34-215 = 41px.
        // liftTopY = 16px is comfortably above the pole tip (by 25px) and stays inside arena!
        const liftTopY = 16;
        const liftDuration = animSpeedMs * 0.32;
        const glideDuration = animSpeedMs * 0.38;
        const dropDuration = animSpeedMs * 0.30;

        el.style.transition = `top ${{liftDuration}}ms ease-out, transform 0.2s ease`;
        el.style.top = liftTopY + 'px';
        el.classList.add('lifted');

        // Phase 2: Glide horizontally to target peg
        setTimeout(() => {{
            el.style.transition = `left ${{glideDuration}}ms ease-in-out`;
            el.style.left = targetLeftX + 'px';

            // Phase 3: Drop down onto the target stack
            setTimeout(() => {{
                el.style.transition = `top ${{dropDuration}}ms cubic-bezier(0.25, 1, 0.5, 1), transform 0.2s ease`;
                el.style.top = targetTopY + 'px';
                el.classList.remove('lifted');

                // Transfer in internal model
                pegs[fromPeg].pop();
                pegs[toPeg].push(diskNum);

                setTimeout(() => {{
                    if (onComplete) onComplete();
                }}, dropDuration);
            }}, glideDuration);
        }}, liftDuration);
    }}

    // =========================================================================
    // PLAY MODE: MANUAL CLICK TO PICK & DROP
    // =========================================================================
    function handlePegClick(peg) {{
        if (MODE !== 'play') return;
        hideAlert();

        if (selectedPeg === null) {{
            // Select source peg: pick up top disk
            if (pegs[peg].length === 0) {{
                showAlert("⚠️ Peg " + peg + " is empty! Click a peg that has disks.", "error");
                return;
            }}
            selectedPeg = peg;
            pegElements[peg].classList.add('selected-source');
            const topDisk = pegs[peg][pegs[peg].length - 1];
            diskElements[topDisk].classList.add('lifted');
        }} else if (selectedPeg === peg) {{
            // Deselect / Put back down
            const topDisk = pegs[peg][pegs[peg].length - 1];
            diskElements[topDisk].classList.remove('lifted');
            pegElements[selectedPeg].classList.remove('selected-source');
            selectedPeg = null;
        }} else {{
            // Attempt to move from selectedPeg to this peg
            const fromPeg = selectedPeg;
            const toPeg = peg;
            const movingDisk = pegs[fromPeg][pegs[fromPeg].length - 1];
            const targetTopDisk = pegs[toPeg].length > 0 ? pegs[toPeg][pegs[toPeg].length - 1] : null;

            // Legality Check: Cannot place larger disk on smaller disk
            if (targetTopDisk !== null && movingDisk > targetTopDisk) {{
                // Illegal move!
                showAlert(`❌ Illegal Move: Cannot place Disk ${{movingDisk}} onto smaller Disk ${{targetTopDisk}}!`, "error");
                const diskEl = diskElements[movingDisk];
                diskEl.classList.add('shake');
                setTimeout(() => {{
                    diskEl.classList.remove('shake');
                    diskEl.classList.remove('lifted');
                    pegElements[fromPeg].classList.remove('selected-source');
                    selectedPeg = null;
                }}, 450);
                return;
            }}

            // Valid Move!
            pegElements[fromPeg].classList.remove('selected-source');
            selectedPeg = null;

            moveHistory.push({{ disk: movingDisk, from: fromPeg, to: toPeg }});
            currentStep++;

            animateMove(movingDisk, fromPeg, toPeg, () => {{
                updateHUD();
                checkWinCondition();
            }});
        }}
    }}

    function undoMove() {{
        if (MODE !== 'play' || moveHistory.length === 0) return;
        const lastMove = moveHistory.pop();
        currentStep--;
        hideAlert();

        animateMove(lastMove.disk, lastMove.to, lastMove.from, () => {{
            updateHUD();
        }});
    }}

    function resetGame() {{
        initGame();
    }}

    function showOptimalHint() {{
        if (MODE !== 'play') return;
        if (moveHistory.some((m, i) => !AUTO_MOVES[i] || m.disk !== AUTO_MOVES[i][0] || m.from !== AUTO_MOVES[i][1] || m.to !== AUTO_MOVES[i][2])) return showAlert("Undo or reset to follow the optimal path.", "success");
        if (AUTO_MOVES && currentStep < AUTO_MOVES.length) {{
            const nextOpt = AUTO_MOVES[currentStep];
            showAlert(`💡 Hint: Move Disk ${{nextOpt[0]}} from Peg ${{nextOpt[1]}} ➔ Peg ${{nextOpt[2]}}`, "success");
        }} else {{
            showAlert("💡 Continue transferring disks to Target Peg C.", "success");
        }}
    }}

    function checkWinCondition() {{
        if (pegs['C'].length === N_DISKS) {{
            document.getElementById('finalMoves').innerText = currentStep;
            document.getElementById('victoryOverlay').classList.add('active');
        }}
    }}

    // =========================================================================
    // SOLVER MODE: STEPPING & AUTO-PLAY
    // =========================================================================
    function stepNext() {{
        if (currentStep >= AUTO_MOVES.length) return;
        const [d, src, tgt] = AUTO_MOVES[currentStep];
        currentStep++;
        updateHUD();
        animateMove(d, src, tgt, () => {{
            if (isPlaying) {{
                if (currentStep < AUTO_MOVES.length) {{
                    playTimer = setTimeout(stepNext, 80);
                }} else {{
                    stopAutoPlay();
                }}
            }}
        }});
    }}

    function stepPrev() {{
        if (currentStep <= 0) return;
        currentStep--;
        const [d, src, tgt] = AUTO_MOVES[currentStep];
        updateHUD();
        // Reverse direction: tgt -> src
        animateMove(d, tgt, src, () => {{
            updateHUD();
        }});
    }}

    function stepStart() {{
        stopAutoPlay();
        initGame();
    }}

    function stepEnd() {{
        stopAutoPlay();
        // Fast forward to end
        pegs['A'] = [];
        pegs['B'] = [];
        pegs['C'] = [];
        for (let d = N_DISKS; d >= 1; d--) pegs['C'].push(d);
        currentStep = AUTO_MOVES.length;
        updateDiskPositions(true);
        updateHUD();
    }}

    function toggleAutoPlay() {{
        if (isPlaying) {{
            stopAutoPlay();
        }} else {{
            startAutoPlay();
        }}
    }}

    function startAutoPlay() {{
        if (currentStep >= AUTO_MOVES.length) {{
            initGame();
        }}
        isPlaying = true;
        document.getElementById('btnAutoPlay').innerText = '⏸️ Pause';
        document.getElementById('btnAutoPlay').classList.remove('primary');
        stepNext();
    }}

    function stopAutoPlay() {{
        isPlaying = false;
        clearTimeout(playTimer);
        const btn = document.getElementById('btnAutoPlay');
        if (btn) {{
            btn.innerText = '▶️ Auto Play';
            btn.classList.add('primary');
        }}
    }}

    // =========================================================================
    // UI HELPERS
    // =========================================================================
    function updateHUD() {{
        document.getElementById('statMoves').innerText = currentStep;

        if (MODE === 'solve') {{
            document.getElementById('statK').innerText = currentStep;
            if (currentStep > 0 && currentStep <= AUTO_MOVES.length) {{
                const [d] = AUTO_MOVES[currentStep - 1];
                document.getElementById('statLsbDisk').innerText = 'Disk ' + d;
            }} else {{
                document.getElementById('statLsbDisk').innerText = '-';
            }}
        }}
    }}

    function showAlert(msg, type) {{
        const el = document.getElementById('alertMsg');
        el.innerText = msg;
        el.className = 'alert-banner ' + type; el.style.display = '';
    }}

    function hideAlert() {{
        const el = document.getElementById('alertMsg');
        el.style.display = 'none';
    }}

    // Speed Slider Handler
    const speedSlider = document.getElementById('speedSlider');
    const speedVal = document.getElementById('speedVal');
    speedSlider.addEventListener('input', (e) => {{
        animSpeedMs = parseInt(e.target.value);
        speedVal.innerText = (animSpeedMs / 1000).toFixed(1) + 's';
    }});

    // Initialize on window load and DOMContentLoaded
    window.addEventListener('DOMContentLoaded', () => initGame());
    window.addEventListener('load', () => {{
        initGame();
        setTimeout(() => updateDiskPositions(false), 50);
    }});
    window.addEventListener('resize', () => updateDiskPositions(false));
</script>
</body>
</html>
"""
    return html_code
