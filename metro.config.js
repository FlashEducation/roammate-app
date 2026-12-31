/* eslint-env node */
const path = require('path');

const { getDefaultConfig } = require('expo/metro-config');
const { withNativeWind } = require('nativewind/metro');

const config = getDefaultConfig(__dirname);

// Watchman refuses to watch some macOS folders (Desktop, Documents) until it is
// granted Full Disk Access, and Metro then hangs on `watch-project` instead of
// failing. Metro's own crawler is a little slower but always works; set
// ROAMMATE_USE_WATCHMAN=1 once watchman is healthy to switch back.
config.resolver.useWatchman = process.env.ROAMMATE_USE_WATCHMAN === '1';

// In the browser build only, screens get src/lib/web/safeArea.tsx instead. It
// lives alone in its folder because Metro remembers resolutions per folder, and
// it is the one file that needs the real library.
const src = path.join(__dirname, 'src') + path.sep;
const webOnly = path.join(__dirname, 'src/lib/web') + path.sep;
config.resolver.resolveRequest = (context, moduleName, platform) => {
  const from = context.originModulePath;
  if (
    platform === 'web' &&
    moduleName === 'react-native-safe-area-context' &&
    from.startsWith(src) &&
    !from.startsWith(webOnly)
  ) {
    return { type: 'sourceFile', filePath: path.join(webOnly, 'safeArea.tsx') };
  }
  return context.resolveRequest(context, moduleName, platform);
};

module.exports = withNativeWind(config, { input: './global.css' });
