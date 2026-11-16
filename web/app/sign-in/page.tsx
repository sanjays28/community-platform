import { brand as platformBrand } from "@platform/config";
import type { Brand } from "@platform/config";
import { en, format } from "@platform/i18n";

// PLACEHOLDER (W1-S0-06): this page only shows that the product name comes from config/ (ADR-0005).
// It has no form, no input fields and no auth logic, and nothing links to it.
// It must be replaced by the real sign-in screen from docs/04-specs/screens/.
export function SignInView({ brand }: { brand: Brand }) {
  return <h1>{format(en.plt.signIn.title, { brand: brand.product.short_name })}</h1>;
}

export default function SignInPage() {
  return <SignInView brand={platformBrand} />;
}
