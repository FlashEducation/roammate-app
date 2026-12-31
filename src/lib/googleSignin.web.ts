/** The browser signs in by redirect (see signInWithGoogle), not with the SDK. */
export const GoogleSignin = {
  configure: (_options: unknown): void => undefined,
  hasPlayServices: async (_options?: unknown): Promise<boolean> => false,
  signIn: async (): Promise<unknown> => null,
  signOut: async (): Promise<null> => null,
};
export const statusCodes = { SIGN_IN_CANCELLED: 'SIGN_IN_CANCELLED' };
