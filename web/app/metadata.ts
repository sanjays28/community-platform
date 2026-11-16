import type { Brand } from "@platform/config";
import type { Metadata } from "next";

/** Page metadata from the configured brand. The product name is never written in code (ADR-0005). */
export function buildMetadata(brand: Brand): Metadata {
  return { title: brand.product.name, description: brand.product.description };
}
