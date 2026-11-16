/** Fills {name} placeholders in a catalogue string, for example format("Sign in to {brand}", { brand }). */
export function format(message: string, values: Record<string, string>): string {
  return message.replace(/\{([A-Za-z0-9_]+)\}/g, (placeholder, key: string) =>
    Object.hasOwn(values, key) ? (values[key] as string) : placeholder,
  );
}
