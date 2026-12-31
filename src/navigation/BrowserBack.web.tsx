import { useNavigation } from '@react-navigation/native';
import { useEffect } from 'react';

/**
 * Makes the browser's back button leave a screen rather than the site.
 *
 * One history entry is kept for each screen open above the tabs, and the two
 * are brought level whichever side moved.
 */
export function BrowserBack(): null {
  const navigation = useNavigation<any>();

  useEffect(() => {
    const depthOf = () => (navigation.getState()?.index ?? 0) as number;
    let entries = 0;
    let ignoring = 0;

    const level = () => {
      const depth = depthOf();
      while (entries < depth) {
        entries += 1;
        window.history.pushState({ depth: entries }, '');
      }
      if (entries > depth) {
        const back = entries - depth;
        entries = depth;
        ignoring += 1;
        window.history.go(-back);
      }
    };

    const onPop = () => {
      if (ignoring > 0) {
        ignoring -= 1;
        return;
      }
      if (entries > 0) entries -= 1;
      if (depthOf() > entries && navigation.canGoBack()) navigation.goBack();
    };

    level();
    window.addEventListener('popstate', onPop);
    const unsubscribe = navigation.addListener('state', level);
    return () => {
      window.removeEventListener('popstate', onPop);
      unsubscribe();
    };
  }, [navigation]);

  return null;
}
