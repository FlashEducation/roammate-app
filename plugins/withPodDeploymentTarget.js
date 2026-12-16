// Injects a post_install hook into the generated iOS Podfile that raises every
// pod's IPHONEOS_DEPLOYMENT_TARGET to at least 15.1. Newer Xcode versions treat
// pod targets below 15.0 as hard errors, which is what failed the EAS build on
// the latest image (React Native pods default to 13.4, others to 9.0/10.0).
const { withDangerousMod } = require('@expo/config-plugins');
const fs = require('fs');
const path = require('path');

const MARKER = 'post_install do |installer|';
const GUARD = 'roammate_deployment_target_fix';
const INJECTION = `${MARKER}
      # ${GUARD}: keep all pod targets at or above the app target (15.1)
      installer.pods_project.targets.each do |target|
        target.build_configurations.each do |cfg|
          current = cfg.build_settings['IPHONEOS_DEPLOYMENT_TARGET']
          if current.nil? || current.to_f < 15.1
            cfg.build_settings['IPHONEOS_DEPLOYMENT_TARGET'] = '15.1'
          end
        end
      end`;

module.exports = function withPodDeploymentTarget(config) {
  return withDangerousMod(config, [
    'ios',
    async (config) => {
      const podfilePath = path.join(config.modRequest.platformProjectRoot, 'Podfile');
      const contents = fs.readFileSync(podfilePath, 'utf8');
      if (contents.includes(GUARD)) {
        return config;
      }
      if (!contents.includes(MARKER)) {
        throw new Error('withPodDeploymentTarget: post_install marker not found in Podfile');
      }
      fs.writeFileSync(podfilePath, contents.replace(MARKER, INJECTION));
      return config;
    },
  ]);
};
