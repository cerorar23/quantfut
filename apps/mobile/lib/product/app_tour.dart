import 'package:flutter/material.dart';

import '../l10n/app_locale.dart';
import 'qf_shapes.dart';
import 'qf_theme.dart';

/// Preferencia que recuerda que el recorrido ya se mostró. Subir la versión lo vuelve a ofrecer a todos.
const appTourKey = 'app_tour';
const appTourVersion = 'v1';

/// Un paso del recorrido. Sin `target` la tarjeta va centrada (bienvenida).
class AppTourStep {
  const AppTourStep({
    required this.tag,
    required this.title,
    required this.lead,
    required this.body,
    required this.icon,
    this.target,
  });

  final String tag;
  final String title;
  final String lead;
  final String body;
  final IconData icon;
  final GlobalKey? target;
}

/// Rectángulo en pantalla del widget de `key`, o null si no está montado.
Rect? appTourRect(GlobalKey key) {
  final box = key.currentContext?.findRenderObject();
  if (box is! RenderBox || !box.attached || !box.hasSize) return null;
  return box.localToGlobal(Offset.zero) & box.size;
}

/// Recorrido guiado: oscurece la pantalla, deja a la vista el elemento de cada paso y muestra una tarjeta
/// CyberCore en la mitad libre. Los pasos cuyo elemento no está en pantalla se omiten. El botón atrás lo cierra.
Future<void> showAppTour(BuildContext context, List<AppTourStep> steps) {
  final visible = [
    for (final step in steps)
      if (step.target == null || appTourRect(step.target!) != null) step,
  ];
  if (visible.isEmpty) return Future.value();
  return Navigator.of(context, rootNavigator: true).push(
    PageRouteBuilder<void>(
      opaque: false,
      barrierDismissible: false,
      transitionDuration: const Duration(milliseconds: 220),
      reverseTransitionDuration: const Duration(milliseconds: 160),
      pageBuilder: (_, _, _) => AppTourView(steps: visible),
      transitionsBuilder: (_, animation, _, child) =>
          FadeTransition(opacity: animation, child: child),
    ),
  );
}

class AppTourView extends StatefulWidget {
  const AppTourView({super.key, required this.steps});
  final List<AppTourStep> steps;

  @override
  State<AppTourView> createState() => _AppTourViewState();
}

class _AppTourViewState extends State<AppTourView> {
  int index = 0;

  void _go(int next) {
    if (next >= widget.steps.length) {
      Navigator.of(context).maybePop();
      return;
    }
    if (next < 0) return;
    setState(() => index = next);
  }

  @override
  Widget build(BuildContext context) {
    final media = MediaQuery.of(context);
    final step = widget.steps[index];
    final hole = step.target == null
        ? null
        : appTourRect(step.target!)?.inflate(6);
    final onTop = hole != null && hole.center.dy > media.size.height * 0.5;
    final duration = media.disableAnimations
        ? Duration.zero
        : const Duration(milliseconds: 260);
    return Material(
      type: MaterialType.transparency,
      child: Stack(
        children: [
          // Absorbe los toques: durante el recorrido la pantalla de debajo no responde.
          Positioned.fill(
            child: GestureDetector(
              behavior: HitTestBehavior.opaque,
              onTap: () {},
              child: TweenAnimationBuilder<Rect?>(
                tween: RectTween(
                  end:
                      hole ??
                      Rect.fromCenter(
                        center: media.size.center(Offset.zero),
                        width: 0,
                        height: 0,
                      ),
                ),
                duration: duration,
                curve: Curves.easeOutCubic,
                builder: (_, rect, _) =>
                    CustomPaint(painter: _SpotlightPainter(rect)),
              ),
            ),
          ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: AnimatedAlign(
                duration: duration,
                curve: Curves.easeOutCubic,
                alignment: hole == null
                    ? Alignment.center
                    : onTop
                    ? Alignment.topCenter
                    : Alignment.bottomCenter,
                child: ConstrainedBox(
                  constraints: const BoxConstraints(maxWidth: 440),
                  child: AnimatedSwitcher(
                    duration: duration,
                    child: _TourCard(
                      key: ValueKey(index),
                      step: step,
                      index: index,
                      total: widget.steps.length,
                      onNext: () => _go(index + 1),
                      onBack: () => _go(index - 1),
                      onClose: () => Navigator.of(context).maybePop(),
                    ),
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _SpotlightPainter extends CustomPainter {
  _SpotlightPainter(this.hole);
  final Rect? hole;

  @override
  void paint(Canvas canvas, Size size) {
    final dim = Paint()..color = QfColors.bg.withValues(alpha: 0.84);
    final screen = Path()..addRect(Offset.zero & size);
    final rect = hole;
    if (rect == null || rect.isEmpty) {
      canvas.drawPath(screen, dim);
      return;
    }
    final shape = RRect.fromRectAndRadius(rect, const Radius.circular(10));
    canvas.drawPath(
      Path.combine(PathOperation.difference, screen, Path()..addRRect(shape)),
      dim,
    );
    canvas.drawRRect(
      shape,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 6
        ..color = QfColors.cyan.withValues(alpha: 0.28)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8),
    );
    canvas.drawRRect(
      shape,
      Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2
        ..color = QfColors.cyan,
    );
  }

  @override
  bool shouldRepaint(_SpotlightPainter oldDelegate) => oldDelegate.hole != hole;
}

class _TourCard extends StatelessWidget {
  const _TourCard({
    super.key,
    required this.step,
    required this.index,
    required this.total,
    required this.onNext,
    required this.onBack,
    required this.onClose,
  });

  final AppTourStep step;
  final int index;
  final int total;
  final VoidCallback onNext;
  final VoidCallback onBack;
  final VoidCallback onClose;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final last = index == total - 1;
    final next = index == 0
        ? l10n.tourStart
        : last
        ? l10n.tourFinish
        : l10n.tourNext;
    return DecoratedBox(
      decoration: BoxDecoration(
        boxShadow: [
          BoxShadow(
            color: QfColors.cyan.withValues(alpha: 0.18),
            blurRadius: 48,
          ),
        ],
      ),
      child: Material(
        color: QfColors.surface,
        shape: const CutCornerBorder(
          cut: 16,
          side: BorderSide(color: QfColors.borderStrong, width: 1.2),
        ),
        child: Semantics(
          scopesRoute: true,
          namesRoute: true,
          explicitChildNodes: true,
          label: step.title,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(18, 12, 10, 14),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Row(
                  children: [
                    _Pill(
                      text: l10n.tourStepOf(index + 1, total),
                      color: QfColors.yellow,
                      filled: true,
                    ),
                    const SizedBox(width: 8),
                    Flexible(
                      child: _Pill(text: step.tag, color: QfColors.cyan),
                    ),
                    const Spacer(),
                    IconButton(
                      key: const ValueKey('tour-close'),
                      tooltip: l10n.tourClose,
                      constraints: const BoxConstraints(
                        minWidth: 44,
                        minHeight: 44,
                      ),
                      onPressed: onClose,
                      icon: const Icon(
                        Icons.close,
                        color: QfColors.text2,
                        size: 20,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 4),
                Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: Row(
                    children: [
                      Container(
                        width: 44,
                        height: 44,
                        alignment: Alignment.center,
                        decoration: ShapeDecoration(
                          color: QfColors.cyan.withValues(alpha: 0.1),
                          shape: const CutCornerBorder(
                            cut: 8,
                            side: BorderSide(color: QfColors.borderStrong),
                          ),
                        ),
                        child: Icon(step.icon, color: QfColors.cyan, size: 22),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Semantics(
                              header: true,
                              liveRegion: true,
                              child: Text(
                                step.title.toUpperCase(),
                                style: const TextStyle(
                                  fontFamily: qfDisplay,
                                  fontWeight: FontWeight.w700,
                                  fontSize: 22,
                                  height: 1.1,
                                  letterSpacing: 0.6,
                                  color: QfColors.text,
                                ),
                              ),
                            ),
                            const SizedBox(height: 2),
                            Text(
                              step.lead,
                              style: const TextStyle(
                                fontSize: 13,
                                fontWeight: FontWeight.w600,
                                color: QfColors.cyan,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: Text(
                    step.body,
                    style: const TextStyle(
                      fontSize: 14.5,
                      height: 1.45,
                      color: QfColors.text2,
                    ),
                  ),
                ),
                const SizedBox(height: 14),
                Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: _Progress(index: index, total: total),
                ),
                const SizedBox(height: 12),
                Padding(
                  padding: const EdgeInsets.only(right: 8),
                  child: Row(
                    children: [
                      if (!last)
                        TextButton(
                          key: const ValueKey('tour-skip'),
                          onPressed: onClose,
                          style: TextButton.styleFrom(
                            foregroundColor: QfColors.muted,
                            minimumSize: const Size(44, 44),
                          ),
                          child: Text(l10n.tourSkip),
                        ),
                      const Spacer(),
                      if (index > 0) ...[
                        Tooltip(
                          message: l10n.tourBack,
                          child: OutlinedButton(
                            key: const ValueKey('tour-back'),
                            onPressed: onBack,
                            style: OutlinedButton.styleFrom(
                              foregroundColor: QfColors.cyan,
                              minimumSize: const Size(44, 44),
                              padding: const EdgeInsets.symmetric(
                                horizontal: 12,
                              ),
                              side: const BorderSide(
                                color: QfColors.borderStrong,
                              ),
                              shape: const CutCornerBorder(cut: 8),
                            ),
                            child: Icon(
                              Icons.chevron_left,
                              size: 22,
                              semanticLabel: l10n.tourBack,
                            ),
                          ),
                        ),
                        const SizedBox(width: 8),
                      ],
                      FilledButton.icon(
                        key: const ValueKey('tour-next'),
                        onPressed: onNext,
                        style: FilledButton.styleFrom(
                          backgroundColor: QfColors.green,
                          foregroundColor: QfColors.onGreen,
                          minimumSize: const Size(44, 44),
                          padding: const EdgeInsets.symmetric(horizontal: 18),
                          shape: const CutCornerBorder(cut: 8),
                          textStyle: const TextStyle(
                            fontFamily: qfBody,
                            fontWeight: FontWeight.w700,
                            fontSize: 14,
                          ),
                        ),
                        iconAlignment: IconAlignment.end,
                        icon: Icon(
                          last ? Icons.check : Icons.arrow_forward,
                          size: 18,
                        ),
                        label: Text(next),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class _Pill extends StatelessWidget {
  const _Pill({required this.text, required this.color, this.filled = false});
  final String text;
  final Color color;
  final bool filled;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
    decoration: BoxDecoration(
      color: color.withValues(alpha: filled ? 0.16 : 0.08),
      border: Border.all(color: color.withValues(alpha: filled ? 0.7 : 0.35)),
      borderRadius: BorderRadius.circular(999),
    ),
    child: Text(
      text.toUpperCase(),
      maxLines: 1,
      overflow: TextOverflow.ellipsis,
      style: TextStyle(
        fontFamily: qfMono,
        fontWeight: FontWeight.w700,
        fontSize: 10,
        letterSpacing: 0.4,
        color: color,
      ),
    ),
  );
}

/// Barra segmentada: un tramo por paso, los recorridos en cian.
class _Progress extends StatelessWidget {
  const _Progress({required this.index, required this.total});
  final int index;
  final int total;

  @override
  Widget build(BuildContext context) => ExcludeSemantics(
    child: Row(
      children: [
        for (var i = 0; i < total; i++) ...[
          if (i > 0) const SizedBox(width: 4),
          Expanded(
            flex: i == index ? 3 : 1,
            child: Container(
              height: 4,
              decoration: BoxDecoration(
                color: i <= index ? QfColors.cyan : QfColors.track,
                borderRadius: BorderRadius.circular(2),
              ),
            ),
          ),
        ],
      ],
    ),
  );
}
