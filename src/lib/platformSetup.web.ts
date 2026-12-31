import { Alert, Dimensions, Share, type AlertButton } from 'react-native';

/**
 * What the browser lacks, filled in once so the screens stay the app's own.
 *
 * Must be imported before any screen: some read the window size as they load.
 */

/**
 * Screens that measure the window were drawn for a phone, so they are told one
 * phone's width however wide the page is; public/index.html styles the rest.
 */
export const MAX_WIDTH = 480;
const MAX_HEIGHT = 920;

type Sized = { width: number; height: number };
function column<T extends Sized>(size: T): T {
  if (size.width <= MAX_WIDTH) return size;
  return { ...size, width: MAX_WIDTH, height: Math.min(size.height, MAX_HEIGHT) };
}

const get = Dimensions.get.bind(Dimensions);
Dimensions.get = (dim) => (dim === 'window' ? column(get(dim)) : get(dim));
const listen = Dimensions.addEventListener.bind(Dimensions);
Dimensions.addEventListener = (type, handler) =>
  listen(type, ({ window, screen }) => handler({ window: column(window), screen }));

/**
 * react-native-web's Alert does nothing at all, and the app confirms every
 * block, report, sign-out and deletion through it.
 */
const queue: Promise<void>[] = [];
function showAlert(title: string, message?: string, buttons?: AlertButton[]): void {
  const previous = queue[queue.length - 1] ?? Promise.resolve();
  const shown = previous.then(
    () =>
      new Promise<void>((resolve) => {
        const list: AlertButton[] = buttons?.length ? buttons : [{ text: 'OK' }];
        const returnTo = document.activeElement as HTMLElement | null;
        const dialog = document.createElement('dialog');
        dialog.className = 'rm-alert';
        dialog.setAttribute('role', 'alertdialog');
        dialog.setAttribute('aria-label', title);

        const heading = document.createElement('h2');
        heading.textContent = title;
        dialog.append(heading);
        if (message) {
          const body = document.createElement('p');
          body.textContent = message;
          dialog.append(body);
        }

        const close = (button?: AlertButton) => {
          dialog.close();
          dialog.remove();
          returnTo?.focus?.();
          resolve();
          button?.onPress?.();
        };
        const row = document.createElement('div');
        if (list.length === 2) row.className = 'pair';
        for (const button of list) {
          const element = document.createElement('button');
          element.type = 'button';
          element.textContent = button.text ?? 'OK';
          element.className = button.style ?? 'default';
          element.onclick = () => close(button);
          row.append(element);
        }
        dialog.append(row);
        // Escape means what the cancel button means, and nothing if there is none.
        dialog.addEventListener('cancel', (event) => {
          event.preventDefault();
          const cancel = list.find((b) => b.style === 'cancel') ?? (list.length === 1 ? list[0] : null);
          if (cancel) close(cancel);
        });
        document.body.append(dialog);
        dialog.showModal();
      }),
  );
  queue.push(shown);
  void shown.then(() => queue.splice(queue.indexOf(shown), 1));
}
Alert.alert = showAlert;

/** Desktop browsers mostly have no share sheet, so the link is copied instead. */
const share = Share.share.bind(Share);
Share.share = async (content, options) => {
  if (typeof navigator.share === 'function') {
    return share(content, options).catch(() => ({ action: Share.dismissedAction }));
  }
  await navigator.clipboard.writeText('message' in content ? content.message : content.url);
  Alert.alert('Copied', 'Paste it into a message to share it.');
  return { action: Share.sharedAction };
};
