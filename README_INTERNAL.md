# README Interno - Governança de IA e Controle de Versão

> [!IMPORTANT]
> **DIRETRIZ MANDATÓRIA DE INICIALIZAÇÃO:**  
> Em todas as futuras interações e manutenções deste projeto, a Inteligência Artificial **DEVE** ler este arquivo (`README_INTERNAL.md`) primeiro para compreender o contexto, regras de negócio restritas, arquitetura do código e políticas de integridade antes de sugerir ou fazer qualquer alteração.

---

## 1. Mapeamento do Estado Atual do Projeto

### Arquivos e Componentes:
- **`index.html` (Web GUI Principal):** 
  - Interface baseada em abas:
    - *Aba 1 (Calculadora & Otimização):* Modulação de estoques, tipo de solver (Contínuo vs Inteiro), botão de Otimizar físico, e exibição das barras de progresso simples.
    - *Aba 2 (Configurar Receitas):* Permite redefinir os coeficientes de custo de ingredientes e lucro unitário na memória JS.
  - Relatório de limites: Barras de progresso horizontais representando o limite individual de pizzas permitidas por ingrediente, destacando em vermelho o "Recurso Crítico" (menor limite finito).
  - Rodapé unificado: `John's Pizzaria | Stack - Python, HTML5, CSS3, JavaScript`.
- **`otimizar_pizzaria_gui.py` (Launcher Python):** Servidor HTTP local que lê portas dinâmicas e inicia o navegador.
- **`otimizar_pizzaria.py` (CLI Python):** Executa o comparativo tabular entre programação linear contínua e inteira, exibindo a tabela com os limites de produção e recursos críticos.

---

## 2. Lógica de Otimização e Sincronia de Estado

- **Variável de Receitas (`RECEITAS` em JS):** É um array dinâmico em memória. Ao ser editado na Aba 2, ele sobrescreve os coeficientes anteriores e força o recálculo do otimizador na Aba 1.
- **Algoritmo Contínuo (Simplex 2D Simplificado):** Executa a interseção de todas as restrições (não-negatividade + insumos) encontrando os vértices do poliedro e selecionando o ótimo real em números fracionados.
- **Relatório de Limites:** O limite de pizzas de cada ingrediente é calculado por: $LimitePizzas_i = \frac{EstoqueInicial_i}{ConsumoUnitarioMedio_i}$. A largura da barra corresponde a: $\frac{LimitePizzas_i}{30} \times 100\%$.

---

## 3. Checklist de Integridade e Clean Code

Ao propor alterações de código, certifique-se de validar os seguintes pontos:

- [ ] **Sincronização:** Garantir que o array `RECEITAS` da Aba 2 sincronize corretamente os dados para o Otimizador Linear e Otimizador Inteiro.
- [ ] **Responsividade:** As barras simples e o painel de abas devem se comportar fluidamente em resoluções a partir de 320px de largura.
- [ ] **Zero Dependências:** Manter a aplicação leve, rápida e executável nativamente em qualquer navegador moderno.
