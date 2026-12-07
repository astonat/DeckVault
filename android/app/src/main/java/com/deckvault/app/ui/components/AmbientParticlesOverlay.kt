package com.deckvault.app.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameNanos
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.rotate
import com.deckvault.app.model.AmbientEffect
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

private data class AmbientParticle(
    var x: Float,
    var y: Float,
    var vx: Float,
    var vy: Float,
    var radius: Float,
    var alpha: Float,
    var phase: Float,
    var rot: Float,
    var vrot: Float,
)

@Composable
fun AmbientParticlesOverlay(
    effect: AmbientEffect,
    densityPct: Float,
    speedPct: Float,
    opacityPct: Float,
    tintWithAccent: Boolean,
    accentColor: Color,
    isLightSurface: Boolean,
    paused: Boolean,
    modifier: Modifier = Modifier,
) {
    if (effect == AmbientEffect.NONE || paused) return

    var frameTick by remember { mutableLongStateOf(0L) }
    val particles = remember(effect) { mutableListOf<AmbientParticle>() }
    val matrixCols = remember(effect) { mutableListOf<Float>() }

    LaunchedEffect(effect, paused) {
        var lastNs = 0L
        while (true) {
            withFrameNanos { nowNs ->
                val dt = if (lastNs == 0L) 0.016f else ((nowNs - lastNs) / 1_000_000_000f).coerceIn(0.001f, 0.05f)
                lastNs = nowNs
                frameTick = nowNs
                // Position updates happen in DrawScope where exact canvas size is known, using dt stored below
                if (particles.isNotEmpty() || effect == AmbientEffect.MATRIX) {
                    // no-op; frameTick drives Canvas redraw
                }
                val _unused = dt
            }
        }
    }

    var lastDrawNs = remember { 0L }

    Canvas(modifier = modifier.fillMaxSize()) {
        val nowNs = frameTick
        val dt = if (lastDrawNs == 0L || nowNs <= lastDrawNs) 0.016f else ((nowNs - lastDrawNs) / 1_000_000_000f).coerceIn(0.001f, 0.05f)
        lastDrawNs = nowNs

        val w = size.width.coerceAtLeast(1f)
        val h = size.height.coerceAtLeast(1f)
        val spd = (speedPct / 100f).coerceIn(0.25f, 2.5f)
        val op = (opacityPct / 100f).coerceIn(0.08f, 1f)
        val dens = (densityPct / 100f).coerceIn(0.15f, 1.8f)

        val baseCount = when (effect) {
            AmbientEffect.RAIN -> 95
            AmbientEffect.STARS -> 105
            AmbientEffect.SAKURA -> 38
            AmbientEffect.FIREFLIES -> 30
            else -> 68
        }
        val want = (baseCount * dens).toInt().coerceAtLeast(10)

        fun spawn(randomY: Boolean): AmbientParticle {
            val y = if (randomY) Random.nextFloat() * h else if (effect == AmbientEffect.EMBERS) h + 16f else -16f
            return when (effect) {
                AmbientEffect.SNOW -> AmbientParticle(
                    x = Random.nextFloat() * w, y = y,
                    vx = (-10f + Random.nextFloat() * 20f), vy = (36f + Random.nextFloat() * 54f),
                    radius = 2.5f + Random.nextFloat() * 4.5f, alpha = 0.35f + Random.nextFloat() * 0.55f,
                    phase = Random.nextFloat() * 6.28f, rot = 0f, vrot = 0f,
                )
                AmbientEffect.RAIN -> AmbientParticle(
                    x = Random.nextFloat() * (w + 140f) - 70f, y = y,
                    vx = -80f - Random.nextFloat() * 45f, vy = 700f + Random.nextFloat() * 420f,
                    radius = 22f + Random.nextFloat() * 28f, alpha = 0.25f + Random.nextFloat() * 0.45f,
                    phase = 0f, rot = 1.4f + Random.nextFloat() * 1.4f, vrot = 0f,
                )
                AmbientEffect.SAKURA -> AmbientParticle(
                    x = Random.nextFloat() * w, y = y,
                    vx = 22f + Random.nextFloat() * 34f, vy = 44f + Random.nextFloat() * 48f,
                    radius = 6f + Random.nextFloat() * 7f, alpha = 0.45f + Random.nextFloat() * 0.40f,
                    phase = Random.nextFloat() * 6.28f, rot = Random.nextFloat() * 360f, vrot = -70f + Random.nextFloat() * 140f,
                )
                AmbientEffect.EMBERS -> AmbientParticle(
                    x = Random.nextFloat() * w, y = y,
                    vx = -22f + Random.nextFloat() * 44f, vy = -(54f + Random.nextFloat() * 80f),
                    radius = 2.4f + Random.nextFloat() * 4.0f, alpha = 0.75f,
                    phase = Random.nextFloat() * 6.28f, rot = 0f, vrot = 0f,
                )
                AmbientEffect.FIREFLIES -> AmbientParticle(
                    x = Random.nextFloat() * w, y = Random.nextFloat() * h,
                    vx = -28f + Random.nextFloat() * 56f, vy = -24f + Random.nextFloat() * 48f,
                    radius = 3.2f + Random.nextFloat() * 4.2f, alpha = 0.85f,
                    phase = Random.nextFloat() * 6.28f, rot = 1.1f + Random.nextFloat() * 1.5f, vrot = 0f,
                )
                else -> AmbientParticle(
                    x = Random.nextFloat() * w, y = Random.nextFloat() * h,
                    vx = 0f, vy = 0f,
                    radius = 1.4f + Random.nextFloat() * 2.6f, alpha = 0.25f + Random.nextFloat() * 0.75f,
                    phase = Random.nextFloat() * 6.28f, rot = 0.8f + Random.nextFloat() * 2.0f, vrot = 0f,
                )
            }
        }

        while (particles.size < want) particles.add(spawn(randomY = true))
        if (particles.size > want) {
            while (particles.size > want) particles.removeAt(particles.lastIndex)
        }

        val tSec = nowNs / 1_000_000_000f
        val defaultSnow = if (isLightSurface) Color(0xFF475569) else Color(0xFFF0F6FF)
        val defaultRain = if (isLightSurface) Color(0xFF3B82F6) else Color(0xFFAAD2FF)

        when (effect) {
            AmbientEffect.SNOW -> {
                val col = if (tintWithAccent) accentColor else defaultSnow
                particles.forEach { p ->
                    p.y += p.vy * spd * dt
                    p.x += (p.vx + sin(tSec * 1.1f + p.phase) * 26f) * spd * dt
                    if (p.y > h + 12f) { p.y = -12f; p.x = Random.nextFloat() * w }
                    if (p.x > w + 16f) p.x = -16f else if (p.x < -16f) p.x = w + 16f
                    drawCircle(color = col.copy(alpha = (p.alpha * op).coerceIn(0f, 1f)), radius = p.radius, center = Offset(p.x, p.y))
                }
            }
            AmbientEffect.RAIN -> {
                val col = if (tintWithAccent) accentColor else defaultRain
                particles.forEach { p ->
                    p.y += p.vy * spd * dt
                    p.x += p.vx * spd * dt
                    if (p.y > h + 30f) { p.y = -30f; p.x = Random.nextFloat() * (w + 140f) - 40f }
                    drawLine(
                        color = col.copy(alpha = (p.alpha * op).coerceIn(0f, 1f)),
                        start = Offset(p.x, p.y),
                        end = Offset(p.x - p.vx * 0.032f, p.y - p.radius),
                        strokeWidth = p.rot,
                        cap = StrokeCap.Round,
                    )
                }
            }
            AmbientEffect.SAKURA -> {
                val col = if (tintWithAccent) accentColor else Color(0xFFF9A8D4)
                particles.forEach { p ->
                    p.y += p.vy * spd * dt
                    p.x += (p.vx + sin(tSec * 1.3f + p.phase) * 28f) * spd * dt
                    p.rot += p.vrot * spd * dt
                    if (p.y > h + 20f) { p.y = -18f; p.x = Random.nextFloat() * w }
                    if (p.x > w + 24f) p.x = -24f
                    rotate(degrees = p.rot, pivot = Offset(p.x, p.y)) {
                        drawOval(
                            color = col.copy(alpha = (p.alpha * op).coerceIn(0f, 1f)),
                            topLeft = Offset(p.x - p.radius, p.y - p.radius * 0.56f),
                            size = Size(p.radius * 2f, p.radius * 1.12f),
                        )
                    }
                }
            }
            AmbientEffect.EMBERS -> {
                particles.forEach { p ->
                    p.y += p.vy * spd * dt
                    p.x += (p.vx + sin(tSec * 2.1f + p.phase) * 24f) * spd * dt
                    if (p.y < -18f) { p.y = h + 14f; p.x = Random.nextFloat() * w }
                    val fade = (p.y / (h * 0.85f)).coerceIn(0.1f, 1f)
                    val col = if (tintWithAccent) accentColor else if (p.radius > 4.2f) Color(0xFFFB923C) else Color(0xFFFACC15)
                    drawCircle(color = col.copy(alpha = (fade * 0.85f * op).coerceIn(0f, 1f)), radius = p.radius, center = Offset(p.x, p.y))
                }
            }
            AmbientEffect.FIREFLIES -> {
                val col = if (tintWithAccent) accentColor else Color(0xFFBEF264)
                particles.forEach { p ->
                    p.x += (p.vx + sin(tSec * 0.7f + p.phase) * 18f) * spd * dt
                    p.y += (p.vy + cos(tSec * 0.6f + p.phase) * 18f) * spd * dt
                    if (p.x < -24f) p.x = w + 24f else if (p.x > w + 24f) p.x = -24f
                    if (p.y < -24f) p.y = h + 24f else if (p.y > h + 24f) p.y = -24f
                    val glow = 0.25f + 0.75f * (0.5f + 0.5f * sin(tSec * p.rot + p.phase))
                    val rMax = p.radius * 4.2f
                    drawCircle(
                        brush = Brush.radialGradient(
                            colors = listOf(col.copy(alpha = (glow * op).coerceIn(0f, 1f)), col.copy(alpha = 0f)),
                            center = Offset(p.x, p.y),
                            radius = rMax,
                        ),
                        radius = rMax,
                        center = Offset(p.x, p.y),
                    )
                }
            }
            AmbientEffect.STARS -> {
                val col = if (tintWithAccent) accentColor else defaultSnow
                particles.forEach { p ->
                    val tw = 0.35f + 0.65f * (0.5f + 0.5f * sin(tSec * p.rot + p.phase))
                    drawCircle(color = col.copy(alpha = (p.alpha * tw * op).coerceIn(0f, 1f)), radius = p.radius, center = Offset(p.x, p.y))
                }
            }
            AmbientEffect.MATRIX -> {
                val cols = (w / 32f).toInt().coerceAtLeast(12)
                if (matrixCols.size != cols) {
                    matrixCols.clear()
                    repeat(cols) { matrixCols.add(Random.nextFloat() * h) }
                }
                for (i in 0 until cols) {
                    val x = i * 32f + 12f
                    val y = matrixCols[i]
                    for (t in 0 until 6) {
                        val yy = y - t * 20f
                        if (yy in -20f..h + 20f) {
                            val a = ((1f - t * 0.16f) * 0.72f * op).coerceIn(0f, 1f)
                            drawCircle(color = accentColor.copy(alpha = a), radius = if (t == 0) 4.2f else 3.0f, center = Offset(x, yy))
                        }
                    }
                    matrixCols[i] = y + (140f + (i % 5) * 35f) * spd * dt
                    if (matrixCols[i] > h + 140f) matrixCols[i] = -Random.nextFloat() * 180f
                }
            }
            AmbientEffect.NONE -> Unit
        }
    }
}
