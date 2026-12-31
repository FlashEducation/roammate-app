// app.json is the app. The browser build (scripts/build-web.sh) adds only where
// it is served from, so nothing about the iPhone build changes.
module.exports = ({ config }) =>
  process.env.ROAMMATE_WEB
    ? {
        ...config,
        web: { bundler: 'metro', output: 'single' },
        experiments: { ...config.experiments, baseUrl: '/app' },
      }
    : config;
