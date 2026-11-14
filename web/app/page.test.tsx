import { en } from "@platform/i18n";
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";

import Page from "./page";

afterEach(cleanup);

describe("W1-S0-01 placeholder page", () => {
  it("W1-S0-01 placeholder page renders its text from the i18n catalogue", () => {
    render(<Page />);
    expect(screen.getByText(en.plt.home.placeholderStatus)).toBeTruthy();
  });

  it("W1-S0-01 placeholder page contains no hard-coded text of its own", () => {
    const { container } = render(<Page />);
    expect(container.textContent).toBe(en.plt.home.placeholderStatus);
  });
});
