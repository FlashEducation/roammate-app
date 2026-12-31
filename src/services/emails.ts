import { supabase } from '@/lib/supabase';

/** Which emails somebody wants. Sign-in and password emails are not optional. */
export interface EmailPreferences {
  messages: boolean;
  /** Matches, join requests and invitations. */
  activity: boolean;
}

export async function getEmailPreferences(): Promise<EmailPreferences> {
  const { data, error } = await supabase.rpc('my_email_preferences');
  if (error) throw error;
  return data?.[0] ?? { messages: true, activity: true };
}

export async function setEmailPreferences(next: EmailPreferences): Promise<void> {
  const { error } = await supabase.rpc('set_my_email_preferences', {
    p_messages: next.messages,
    p_activity: next.activity,
  });
  if (error) throw error;
}

/** Tells the server a chat is open, so nobody is emailed about what they have read. */
export function markThreadSeen(threadId: string): void {
  void supabase.rpc('mark_thread_seen', { p_thread_id: threadId }).then(() => undefined);
}
