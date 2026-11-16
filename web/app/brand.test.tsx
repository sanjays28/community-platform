import { loadConfigFromDir } from "@platform/config/load";
import { brand as buildBrand } from "@platform/config";
import { cleanup, render } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import { metadata } from "./layout";
import { buildMetadata } from "./metadata";
import SignInPage, { SignInView } from "./sign-in/page";
import { copyConfig, edit, neutralName } from "../test-support/config";

afterEach(cleanup);

function renamedBrand() {
  const dir = copyConfig();
  const name = neutralName();
  edit(dir, "platform/brand.json", (b) => {
    const product = b.product as { name: string; short_name: string };
    product.name = name;
    product.short_name = name;
  });
  return { name, brand: loadConfigFromDir(dir).brand };
}

describe("W1-S0-06 brand in the web app", () => {
  it("W1-S0-06 the page title comes from the configured product name", () => {
    expect(metadata.title).toBe(buildBrand.product.name);
  });

  it("W1-S0-06 changing product.name changes the web title with no other edit", () => {
    const { name, brand } = renamedBrand();
    expect(buildMetadata(brand).title).toBe(name);
  });

  it("W1-S0-06 changing product.name changes the sign-in page with no other edit", () => {
    const { name, brand } = renamedBrand();
    const { container } = render(<SignInView brand={brand} />);
    expect(container.textContent).toContain(name);
  });

  it("W1-S0-06 the sign-in page shows the configured short name through an i18n string", () => {
    const { container } = render(<SignInPage />);
    expect(container.textContent).toContain(buildBrand.product.short_name);
  });

  it("W1-S0-06 the sign-in page is a placeholder: no form, no input, no button, no link", () => {
    const { container } = render(<SignInPage />);
    expect(container.querySelector("form, input, textarea, select, button, a")).toBeNull();
  });
});
