// Botão flutuante do sumário + definições do glossário por toque.
document.addEventListener("nav", () => {
  const details = document.querySelector<HTMLDetailsElement>("details#sumario")
  const fab = document.querySelector<HTMLAnchorElement>(".mobile-toc-fab")

  if (details && fab) {
    // o botão só aparece depois que o sumário saiu por cima da tela
    const io = new IntersectionObserver(([entry]) => {
      const passed = !entry.isIntersecting && entry.boundingClientRect.top < 0
      fab.classList.toggle("visible", passed)
    })
    io.observe(details)

    const back = (e: Event) => {
      e.preventDefault()
      e.stopPropagation() // não deixa o roteador SPA tratar como navegação
      details.open = true
      details.scrollIntoView({ behavior: "instant", block: "start" })
      details.querySelector("summary")?.focus({ preventScroll: true })
    }
    // recolhe ao escolher uma seção; salto instantâneo porque a animação suave do
    // Quartz calcula o destino antes de o sumário recolher e para fora do lugar
    const pick = (e: Event) => {
      const link = (e.target as Element).closest("a")
      if (!link) return
      e.preventDefault()
      e.stopPropagation()
      const id = decodeURIComponent(link.hash.slice(1))
      details.open = false
      history.pushState({}, "", link.hash)
      document.getElementById(id)?.scrollIntoView({ behavior: "instant" })
    }
    fab.addEventListener("click", back)
    details.addEventListener("click", pick)
    window.addCleanup(() => {
      io.disconnect()
      fab.removeEventListener("click", back)
      details.removeEventListener("click", pick)
    })
  }

  // Glossário: no toque não há hover. O termo recebe foco (tabindex no <abbr>) e
  // tocar fora fecha. `pointerup`, não `click`: o Safari do iPhone não dispara
  // click no documento quando se toca em texto comum, nem tira o foco sozinho.
  const onTap = (e: PointerEvent) => {
    if (e.pointerType === "mouse") return
    const term = (e.target as Element).closest<HTMLElement>("abbr[data-tooltip]")
    if (term) {
      term.focus({ preventScroll: true })
    } else if (document.activeElement?.matches("abbr[data-tooltip]")) {
      ;(document.activeElement as HTMLElement).blur()
    }
  }
  document.addEventListener("pointerup", onTap)
  window.addCleanup(() => document.removeEventListener("pointerup", onTap))
})
