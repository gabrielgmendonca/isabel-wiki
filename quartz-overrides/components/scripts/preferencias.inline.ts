// Letra e cor escolhidas pelo leitor. Roda antes do primeiro desenho, sem piscar.
const raiz = document.documentElement
const ler = (k: string) => {
  try {
    return localStorage.getItem(k)
  } catch {
    return null
  }
}

const tema = ler("theme") ?? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
raiz.setAttribute("saved-theme", tema)

const escala = ler("font-scale")
if (escala && ["lg", "xl", "xxl"].includes(escala)) raiz.dataset.fontScale = escala

// Largura medida em letras, não em pixels: com a letra grande, o computador também
// recebe o desenho simples, de uma coluna. 0 celular · 1 médio · 2 três colunas.
const medir = () => {
  const w = window.innerWidth / parseFloat(getComputedStyle(raiz).fontSize)
  const px = { lg: 1.31, xl: 1.53, xxl: 1.78 }[raiz.dataset.fontScale ?? ""] ?? 1.125
  // antes de o CSS chegar o rem ainda é o do navegador: aplica a escala na conta
  const pronto = getComputedStyle(raiz).getPropertyValue("--pronto") !== ""
  const letras = pronto ? w : w / px
  raiz.dataset.w = letras >= 66 ? "2" : letras >= 50 ? "1" : "0"
}
medir()
window.addEventListener("resize", medir)
window.addEventListener("load", medir)
document.addEventListener("letra", medir)
