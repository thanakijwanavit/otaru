// The appearance editor on this origin. It changes nothing until a visitor uses it.
(() => {
  const root = document.documentElement
  const roles = { bg: "--fog", surface: "--paper", text: "--ink", muted: "--ink-2", accent: "--sun", onAccent: "--sun-ink", line: "--line" }
  window.APPEARANCE_CONFIG = {
    storageKey: "akaiwa-appearance",
    position: matchMedia("(max-width: 800px)").matches ? "top-right" : "bottom-right",
    roles,
    modes: { light: {}, dark: {} },
    tokens: [...Object.values(roles), "--ink-3", "--soft", "--night", "--trad", "--sport", "--mixed", "--toprope", "--boulder", "--font", "--r"],
    map: { "--tw-radius": ["--r"], "--tw-ease": ["--ease"] },
    groups: ["colours", "mode", "fonts", "type", "radius", "spacing", "shadow", "motion"],
    fonts: [{ id: "archivo", label: "Archivo", stack: 'Archivo, "Zen Kaku", sans-serif' }]
  }
  const device = matchMedia("(prefers-color-scheme: dark)")
  let mode
  document.addEventListener("appearance:change", ({ detail }) => {
    const next = detail.options["mode.scheme"]
    if (next === mode) return
    mode = next
    root.dataset.theme = !next || next === "auto" ? (device.matches ? "dark" : "light") : next
  })
})()
