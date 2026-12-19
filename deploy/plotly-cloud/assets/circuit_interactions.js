// 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
/**
 * Quantum Circuit Studio - Native Pointer Drag-and-Drop & Eager Interaction Engine
 * Modeled on the high-performance instant eager UX architecture from PlotlyChess.
 */

(function () {
  let gesture = null;
  let sequence = 0;
  let busy = false;
  let busyTimer = null;
  let suppressClickUntil = 0;

  function clearBusy() {
    busy = false;
    if (busyTimer) {
      clearTimeout(busyTimer);
      busyTimer = null;
    }
    const canvas = document.getElementById("circuit-canvas");
    if (canvas) canvas.setAttribute("aria-busy", "false");
    const indicator = document.getElementById("canvas-drop-indicator");
    if (indicator) indicator.style.display = "none";
    document.querySelectorAll(".placed-eager-ghost, .move-ghost, .drag-ghost").forEach((el) => el.remove());
    document.querySelectorAll(".dragging, .drag-source").forEach((el) => el.classList.remove("dragging", "drag-source"));
  }

  function sendAction(action) {
    if (!action) return;
    if (window.dash_clientside && typeof window.dash_clientside.set_props === "function") {
      busy = true;
      suppressClickUntil = performance.now() + 450;
      if (busyTimer) clearTimeout(busyTimer);
      busyTimer = setTimeout(clearBusy, 3000);
      const canvas = document.getElementById("circuit-canvas");
      if (canvas) canvas.setAttribute("aria-busy", "true");
      window.dash_clientside.set_props("circuit-action", {
        data: { ...action, nonce: ++sequence },
      });
    }
  }

  // Get Plotly layout, axes and plot bounds
  function getPlotlyInfo() {
    const graphDiv = document.getElementById("circuit-canvas");
    if (!graphDiv) return null;
    const plotlyDiv = graphDiv.querySelector(".js-plotly-plot") || graphDiv;
    const container = document.querySelector(".canvas-container") || graphDiv;
    const cRect = container.getBoundingClientRect();
    const gRect = graphDiv.getBoundingClientRect();

    // Query plot background or drag overlay
    const plotBg = graphDiv.querySelector(".plotbg") || graphDiv.querySelector(".nsewdrag");
    let pRect = plotBg ? plotBg.getBoundingClientRect() : null;

    if (!pRect || pRect.width === 0) {
      // Deterministic layout margins matching circuit_plotly.py: l=68, r=20, t=16, b=16
      const pw = Math.max(100, gRect.width - 88);
      const ph = Math.max(80, Math.min(gRect.height - 32, 240));
      pRect = {
        left: gRect.left + 68,
        right: gRect.left + 68 + pw,
        top: gRect.top + 16,
        bottom: gRect.top + 16 + ph,
        width: pw,
        height: ph,
      };
    }

    const layout = plotlyDiv._fullLayout || graphDiv._fullLayout;
    const xa = layout?.xaxis;
    const ya = layout?.yaxis;

    // Total slots
    let totalSlots = 14;
    if (xa && Array.isArray(xa.tickvals) && xa.tickvals.length > 0) {
      totalSlots = xa.tickvals.length;
    } else if (xa && xa.range) {
      totalSlots = Math.max(12, Math.round(xa.range[1] + 0.2));
    }

    // Number of qubits & classical bits
    let numQubits = 2;
    const qubitBadge = document.getElementById("badge-num-qubits");
    if (qubitBadge) {
      const m = qubitBadge.textContent.match(/\d+/);
      if (m) numQubits = parseInt(m[0], 10);
    } else if (ya && Array.isArray(ya.tickvals)) {
      const qTicks = ya.tickvals.filter((v) => v <= 0 && Number.isInteger(v));
      if (qTicks.length > 0) numQubits = qTicks.length;
    }

    let numClbits = 2;
    const clbitBadge = document.getElementById("badge-num-clbits");
    if (clbitBadge) {
      const m = clbitBadge.textContent.match(/\d+/);
      if (m) numClbits = parseInt(m[0], 10);
    }

    // Axes data ranges
    const xRange = (xa && xa.range) ? xa.range : [-0.8, totalSlots - 0.2];
    let yRange;
    if (ya && ya.range) {
      yRange = ya.range;
    } else {
      const clWireY = numClbits > 0 ? -numQubits - 0.3 : null;
      const yBottom = clWireY !== null ? clWireY - 0.6 : -(numQubits - 1) - 0.6;
      yRange = [yBottom, 0.6];
    }

    return {
      graphDiv,
      plotlyDiv,
      container,
      cRect,
      pRect,
      xa,
      ya,
      totalSlots,
      numQubits,
      numClbits,
      xRange,
      yRange,
    };
  }

  // Find exact screen pixel coordinate of (slot, -qubit) on the Plotly canvas
  function getSlotPixel(info, slot, qubit) {
    if (!info) return null;
    const { pRect, xa, ya, xRange, yRange } = info;

    let xPx, yPx;
    if (xa && ya && typeof xa.c2p === "function" && typeof ya.c2p === "function") {
      xPx = pRect.left + xa.c2p(slot);
      yPx = pRect.top + ya.c2p(-qubit);
    } else {
      const fracX = (slot - xRange[0]) / (xRange[1] - xRange[0]);
      const fracY = (yRange[1] - (-qubit)) / (yRange[1] - yRange[0]);
      xPx = pRect.left + fracX * pRect.width;
      yPx = pRect.top + fracY * pRect.height;
    }
    return { x: xPx, y: yPx };
  }

  // Calculate circuit (slot, qubit) coordinates and exact screen target from pointer (clientX, clientY)
  function getCanvasSlotFromPoint(clientX, clientY) {
    const info = getPlotlyInfo();
    if (!info) return null;

    const { cRect, pRect, xa, ya, totalSlots, numQubits, xRange, yRange } = info;

    // Check pointer inside canvas container
    if (
      clientX < cRect.left - 10 ||
      clientX > cRect.right + 10 ||
      clientY < cRect.top - 10 ||
      clientY > cRect.bottom + 10
    ) {
      return null;
    }

    let slot = 0;
    let qubit = 0;

    if (xa && ya && typeof xa.p2c === "function" && typeof ya.p2c === "function") {
      const px = Math.max(0, Math.min(pRect.width, clientX - pRect.left));
      const py = Math.max(0, Math.min(pRect.height, clientY - pRect.top));
      const dataX = xa.p2c(px);
      const dataY = ya.p2c(py);
      slot = Math.max(0, Math.min(totalSlots - 1, Math.round(dataX)));
      qubit = Math.max(0, Math.min(numQubits - 1, Math.round(-dataY)));
    } else {
      const fracX = Math.max(0, Math.min(1, (clientX - pRect.left) / pRect.width));
      const dataX = xRange[0] + fracX * (xRange[1] - xRange[0]);
      slot = Math.max(0, Math.min(totalSlots - 1, Math.round(dataX)));

      const fracY = Math.max(0, Math.min(1, (clientY - pRect.top) / pRect.height));
      const dataY = yRange[1] - fracY * (yRange[1] - yRange[0]);
      qubit = Math.max(0, Math.min(numQubits - 1, Math.round(-dataY)));
    }

    const coords = getSlotPixel(info, slot, qubit);
    const targetX = coords ? coords.x : pRect.left + (slot + 0.5) * (pRect.width / totalSlots);
    const targetY = coords ? coords.y : pRect.top + (qubit + 0.5) * (pRect.height / numQubits);

    return { slot, qubit, targetX, targetY, pRect };
  }

  // Get operation placed at (slot, qubit) if any
  function getOperationAt(slot, qubit) {
    const info = getPlotlyInfo();
    if (!info) return null;
    const { plotlyDiv, graphDiv } = info;
    const data = plotlyDiv.data || graphDiv.data;
    if (!data) return null;

    for (const trace of data) {
      if (trace.name === "operations" && Array.isArray(trace.customdata)) {
        for (const item of trace.customdata) {
          if (item && item.slot === slot && item.qubit === qubit) {
            return item;
          }
        }
      }
    }
    return null;
  }

  // Update hover drop indicator centered right on the slot/wire point
  function updateDropIndicator(slotInfo) {
    const indicator = document.getElementById("canvas-drop-indicator");
    if (!indicator) return;

    if (!slotInfo) {
      indicator.style.display = "none";
      return;
    }

    const { targetX, targetY } = slotInfo;
    indicator.style.display = "block";
    indicator.style.left = `${targetX}px`;
    indicator.style.top = `${targetY}px`;
  }

  function getActivePaletteGate() {
    const activeTile =
      document.querySelector(".gate-tile.selected") ||
      document.querySelector(".palette-pane .gate-tile") ||
      document.querySelector(".gate-tile");
    const gateId = activeTile?.dataset.gateId || activeTile?.getAttribute("data-gate-id") || "h";
    const symbol =
      activeTile?.dataset.symbol ||
      activeTile?.getAttribute("data-symbol") ||
      activeTile?.innerText.split("\n")[0] ||
      gateId.toUpperCase();
    const color =
      activeTile?.dataset.color ||
      activeTile?.getAttribute("data-color") ||
      activeTile?.style.backgroundColor ||
      "#0f62fe";
    return { gateId, symbol, color };
  }

  function cleanup() {
    if (gesture && gesture.ghost) {
      gesture.ghost.remove();
    }
    const indicator = document.getElementById("canvas-drop-indicator");
    if (indicator) indicator.style.display = "none";
    gesture = null;
  }

  // 1. Pointer Down
  document.addEventListener("pointerdown", (event) => {
    if (event.button !== 0 || !event.isPrimary) return;

    const target = event.target instanceof Element ? event.target : null;
    if (!target) return;

    // A. Palette gate tile
    const paletteTile = target.closest(".gate-tile");
    if (paletteTile) {
      const gateId = paletteTile.dataset.gateId || paletteTile.getAttribute("data-gate-id") || "h";
      const symbol =
        paletteTile.dataset.symbol ||
        paletteTile.getAttribute("data-symbol") ||
        paletteTile.innerText.split("\n")[0] ||
        gateId.toUpperCase();
      const color =
        paletteTile.dataset.color ||
        paletteTile.getAttribute("data-color") ||
        paletteTile.style.backgroundColor ||
        "#0f62fe";

      gesture = {
        type: "palette_gate",
        source: paletteTile,
        gateId: gateId,
        symbol: symbol,
        color: color,
        id: event.pointerId,
        startX: event.clientX,
        startY: event.clientY,
        dragging: false,
      };

      try {
        paletteTile.setPointerCapture(event.pointerId);
      } catch (_) {}
      return;
    }

    // B. Placed operation gate on circuit
    const canvasContainer = document.querySelector(".canvas-container");
    if (canvasContainer && canvasContainer.contains(target)) {
      const slotInfo = getCanvasSlotFromPoint(event.clientX, event.clientY);
      if (slotInfo) {
        const op = getOperationAt(slotInfo.slot, slotInfo.qubit);
        if (op) {
          gesture = {
            type: "placed_gate",
            source: target,
            opId: op.op_id,
            gateId: op.gate_id || "h",
            symbol: (op.gate_id || "G").toUpperCase(),
            color: "#0f62fe",
            id: event.pointerId,
            startX: event.clientX,
            startY: event.clientY,
            dragging: false,
          };
          try {
            target.setPointerCapture(event.pointerId);
          } catch (_) {}
          return;
        }
      }

      // Record canvas touch for possible click-to-place
      gesture = {
        type: "canvas_click",
        source: target,
        id: event.pointerId,
        startX: event.clientX,
        startY: event.clientY,
        dragging: false,
      };
    }
  });

  // 2. Pointer Move
  document.addEventListener(
    "pointermove",
    (event) => {
      if (!gesture || gesture.id !== event.pointerId) return;

      const dist = Math.hypot(event.clientX - gesture.startX, event.clientY - gesture.startY);

      // Start drag threshold (> 6px)
      if (!gesture.dragging && dist > 6) {
        if (gesture.type === "canvas_click") {
          gesture = null;
          return;
        }

        gesture.dragging = true;
        gesture.source.classList.add("dragging");

        // Create floating drag-ghost element
        const ghost = document.createElement("div");
        ghost.className = "drag-ghost";
        ghost.style.backgroundColor = gesture.color || "#0f62fe";
        ghost.innerHTML = `
          <span class="ghost-sym">${gesture.symbol || "G"}</span>
          <span class="ghost-id">${(gesture.gateId || "").toUpperCase()}</span>
        `;
        ghost.style.left = `${event.clientX}px`;
        ghost.style.top = `${event.clientY}px`;
        document.body.appendChild(ghost);
        gesture.ghost = ghost;
      }

      if (!gesture || !gesture.dragging || !gesture.ghost) return;

      event.preventDefault();
      gesture.ghost.style.left = `${event.clientX}px`;
      gesture.ghost.style.top = `${event.clientY}px`;

      // Check slot under pointer and update drop indicator
      const slotInfo = getCanvasSlotFromPoint(event.clientX, event.clientY);
      updateDropIndicator(slotInfo);
    },
    { passive: false }
  );

  // 3. Pointer Up
  document.addEventListener("pointerup", (event) => {
    if (!gesture || gesture.id !== event.pointerId) return;

    const { source, dragging, ghost, gateId, opId, type, startX, startY } = gesture;
    try {
      if (source.hasPointerCapture(event.pointerId)) {
        source.releasePointerCapture(event.pointerId);
      }
    } catch (_) {}

    source.classList.remove("dragging");

    if (dragging) {
      const slotInfo = getCanvasSlotFromPoint(event.clientX, event.clientY);

      if (slotInfo) {
        // Successful drop on canvas slot: Instant Eager Placement
        if (ghost) {
          ghost.className = "move-ghost placed-eager-ghost";
          ghost.style.transition =
            "left 0.12s cubic-bezier(0.2, 0, 0.2, 1), top 0.12s cubic-bezier(0.2, 0, 0.2, 1), transform 0.12s ease";
          ghost.style.left = `${slotInfo.targetX}px`;
          ghost.style.top = `${slotInfo.targetY}px`;
          ghost.style.transform = "translate(-50%, -50%) scale(1)";
          gesture.ghost = null;
        }

        if (type === "palette_gate") {
          sendAction({
            type: "drop_gate",
            gate_id: gateId,
            slot: slotInfo.slot,
            qubit: slotInfo.qubit,
          });
        } else if (type === "placed_gate") {
          sendAction({
            type: "move_gate",
            op_id: opId,
            slot: slotInfo.slot,
            qubit: slotInfo.qubit,
          });
        }
      } else {
        // Dropped outside canvas: snap back & remove
        if (ghost) {
          ghost.style.transition = "opacity 0.15s ease, transform 0.15s ease";
          ghost.style.opacity = "0";
          ghost.style.transform = "translate(-50%, -50%) scale(0.5)";
          setTimeout(() => ghost.remove(), 150);
          gesture.ghost = null;
        }
      }
      cleanup();
    } else {
      // Short click (< 6px)
      const dist = Math.hypot(event.clientX - startX, event.clientY - startY);

      // If clicked on palette tile, select it
      if (dist < 6 && type === "palette_gate") {
        document.querySelectorAll(".gate-tile").forEach((el) => el.classList.remove("selected"));
        source.classList.add("selected");
        try {
          if (window.dash_clientside && typeof window.dash_clientside.set_props === "function") {
            window.dash_clientside.set_props("store-active-palette-gate", {data: gateId});
          }
        } catch (_) {}
      }

      // Check for click-to-place on empty slot
      const canvasContainer = document.querySelector(".canvas-container");
      if (dist < 6 && canvasContainer && canvasContainer.contains(event.target)) {
        const slotInfo = getCanvasSlotFromPoint(event.clientX, event.clientY);
        if (slotInfo) {
          const existingOp = getOperationAt(slotInfo.slot, slotInfo.qubit);
          if (!existingOp) {
            // Clicked on empty slot: Instant Eager Placement of active palette gate
            const active = getActivePaletteGate();

            const eagerGhost = document.createElement("div");
            eagerGhost.className = "move-ghost placed-eager-ghost";
            eagerGhost.style.backgroundColor = active.color;
            eagerGhost.innerHTML = `
              <span class="ghost-sym">${active.symbol}</span>
              <span class="ghost-id">${active.gateId.toUpperCase()}</span>
            `;
            eagerGhost.style.left = `${slotInfo.targetX}px`;
            eagerGhost.style.top = `${slotInfo.targetY}px`;
            eagerGhost.style.transform = "translate(-50%, -50%) scale(0.85)";
            eagerGhost.style.transition = "transform 0.12s ease-out";
            document.body.appendChild(eagerGhost);
            requestAnimationFrame(() => {
              eagerGhost.style.transform = "translate(-50%, -50%) scale(1)";
            });

            sendAction({
              type: "drop_gate",
              gate_id: active.gateId,
              slot: slotInfo.slot,
              qubit: slotInfo.qubit,
            });
          }
        }
      }
      cleanup();
    }
  });

  // 4. MutationObserver on Canvas (removes eager ghosts once server finishes rendering)
  const observer = new MutationObserver((records) => {
    if (!busy) return;
    let canvasChanged = false;
    for (const record of records) {
      const t = record.target;
      if (t && (t.id === "circuit-canvas" || t.closest?.("#circuit-canvas"))) {
        canvasChanged = true;
        break;
      }
    }
    if (canvasChanged) {
      requestAnimationFrame(() => {
        clearBusy();
      });
    }
  });

  observer.observe(document.documentElement, {
    attributes: true,
    childList: true,
    subtree: true,
  });

  // Cancel & cleanup handlers
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      clearBusy();
      cleanup();
    }
  });

  window.addEventListener("blur", cleanup);

  // Client-side click bridge with fast action suppression
  window.dash_clientside = window.dash_clientside || {};
  window.dash_clientside.interactions = {
    handleCanvasClick: function (clickData) {
      if (!clickData || !clickData.points || clickData.points.length === 0) {
        return window.dash_clientside.no_update;
      }
      if (performance.now() < suppressClickUntil) {
        return window.dash_clientside.no_update;
      }
      return clickData.points[0].customdata;
    },
  };
})();
