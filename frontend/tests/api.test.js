import { expect, test } from "vitest";
import { api, rupiah } from "../lib/api";
test("format rupiah", () => expect(rupiah(40000)).toBe("Rp40.000"));
test("mode contoh memuat film", async () => expect((await api("/api/films")).length).toBeGreaterThan(0));
