// Componente local (não existe no Quartz upstream), copiado em build-time.
// Ícones de traço do site, num lugar só. Decorativos: o rótulo ao lado é que fala.
const FORMAS: Record<string, string> = {
  casa: "M3 11l9-8 9 8M5.500 9.500V21h13V9.500M10 21v-6h4v6",
  lupa: "M17 10.500a6.500 6.500 0 1 1-13 0 6.500 6.500 0 1 1 13 0M15.500 15.500L21 21",
  lista: "M9 6h12M9 12h12M9 18h12M4 6h.01M4 12h.01M4 18h.01",
  letra: "M2 19L8 5l6 14M4.300 14h7.400M21.500 19v-7M21.500 15.500a3 3.500 0 1 1-6 0 3 3.500 0 1 1 6 0",
}

export function Icone({ nome }: { nome: keyof typeof FORMAS }) {
  return (
    <svg class="icone" viewBox="0 0 24 24" aria-hidden="true">
      <path d={FORMAS[nome]} />
    </svg>
  )
}
