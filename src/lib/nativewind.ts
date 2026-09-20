import { LinearGradient } from 'expo-linear-gradient';
import { cssInterop } from 'nativewind';
import { SafeAreaView } from 'react-native-safe-area-context';

/**
 * NativeWind styles React Native's own components out of the box. Third-party
 * components need their `className` mapped onto `style` explicitly, otherwise
 * the class names are silently dropped at runtime.
 *
 * Imported for its side effects from App.tsx, before any screen renders.
 *
 * Reanimated's `Animated.*` components are deliberately NOT registered here.
 * The wrapper cssInterop installs rewrites the `style` prop, and on an
 * Animated.View carrying a style array it drops the absolute insets: the view
 * keeps the width it gets from `left`/`right` but lays out 0pt tall, because
 * `top`/`bottom` never make it through. In the swipe deck that renders every
 * card invisible — the deck looks empty while it still holds cards, and the
 * Like/Pass buttons keep working on cards nobody can see.
 *
 * Nothing in this app puts `className` on an Animated component (they all take
 * `style`), so registering them bought nothing and cost the deck. Style
 * Animated components with `style`, not `className`.
 */
cssInterop(LinearGradient, { className: 'style' });
cssInterop(SafeAreaView, { className: 'style' });
