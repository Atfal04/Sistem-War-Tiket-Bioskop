// Lama web boleh didiamkan sebelum harus masuk lagi (detik). Ubah di sini.
export const IDLE_SECONDS = 60;
export const touchSession = () => { document.cookie = `session=1; Max-Age=${IDLE_SECONDS}; Path=/; SameSite=Lax`; };
export const sessionAlive = () => document.cookie.split("; ").includes("session=1");
export function endSession() {
  document.cookie = "session=; Max-Age=0; Path=/";
  sessionStorage.removeItem("user"); sessionStorage.removeItem("token");
}
