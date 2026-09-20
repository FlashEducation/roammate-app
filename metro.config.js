const { getDefaultConfig } = require('expo/metro-config');
const { withNativeWind } = require('nativewind/metro');

const config = getDefaultConfig(__dirname);

// Watchman refuses to watch some macOS folders (Desktop, Documents) until it is
// granted Full Disk Access, and Metro then hangs on `watch-project` instead of
// failing. Metro's own crawler is a little slower but always works; set
// ROAMMATE_USE_WATCHMAN=1 once watchman is healthy to switch back.
config.resolver.useWatchman = process.env.ROAMMATE_USE_WATCHMAN === '1';

module.exports = withNativeWind(config, { input: './global.css' });
