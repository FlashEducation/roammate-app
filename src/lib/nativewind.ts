import { LinearGradient } from 'expo-linear-gradient';
import { cssInterop } from 'nativewind';
import Animated from 'react-native-reanimated';
import { SafeAreaView } from 'react-native-safe-area-context';

/**
 * NativeWind styles React Native's own components out of the box. Third-party
 * components need their `className` mapped onto `style` explicitly, otherwise
 * the class names are silently dropped at runtime.
 *
 * Imported for its side effects from App.tsx, before any screen renders.
 */
cssInterop(LinearGradient, { className: 'style' });
cssInterop(SafeAreaView, { className: 'style' });
cssInterop(Animated.View, { className: 'style' });
cssInterop(Animated.Text, { className: 'style' });
cssInterop(Animated.ScrollView, { className: 'style' });
