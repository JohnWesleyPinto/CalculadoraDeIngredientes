#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
John's Pizzaria - Calculadora de Otimização de Produção.
Este script resolve o problema de maximização de lucro na produção de pizzas
de Muçarela e Calabresa dadas as restrições de estoque de ingredientes.
Fornece tanto a solução contínua (programação linear relaxada) quanto a inteira (discreta).
"""

from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional


@dataclass(frozen=True)
class Receita:
    """
    Representa a receita de um produto (pizza), contendo seu nome,
    lucro unitário obtido com a venda e o consumo de ingredientes em kg.
    """
    nome: str
    lucro_unitario: float
    consumo_ingredientes: Dict[str, float]


@dataclass(frozen=True)
class Estoque:
    """
    Representa a quantidade disponível de cada ingrediente em kg.
    """
    ingredientes: Dict[str, float]


@dataclass(frozen=True)
class ResultadoOtimizacao:
    """
    Representa a solução calculada pelo otimizador.
    As quantidades de pizza podem ser inteiras ou fracionárias (floats).
    """
    quantidades_pizza: Dict[str, float]
    lucro_total: float
    consumo_total: Dict[str, float]
    estoque_restante: Dict[str, float]


class OtimizadorProducao:
    """
    Classe responsável por executar a otimização de produção.
    Suporta o cálculo da solução contínua analítica e inteira por backtracking.
    """

    def __init__(self, receitas: List[Receita], estoque: Estoque):
        self.receitas = receitas
        self.estoque = estoque
        
        # Atributos de controle da busca interna discreta
        self._melhor_lucro: float = 0.0
        self._melhores_quantidades: Dict[str, int] = {}

    def otimizar_inteira(self) -> ResultadoOtimizacao:
        """
        Executa o algoritmo de busca discreta com backtracking para encontrar
        a combinação inteira de pizzas que maximiza o lucro.
        """
        self._melhor_lucro = 0.0
        self._melhores_quantidades = {receita.nome: 0 for receita in self.receitas}

        quantidades_atuais = {receita.nome: 0 for receita in self.receitas}
        estoque_trabalho = dict(self.estoque.ingredientes)

        self._buscar_solucao_discreta(
            indice_receita=0,
            lucro_acumulado=0.0,
            quantidades_atuais=quantidades_atuais,
            estoque_atual=estoque_trabalho
        )

        consumo_final = self._calcular_consumo_final_discreto(self._melhores_quantidades)
        estoque_restante = self._calcular_estoque_restante(consumo_final)

        # Converte para float para manter tipo consistente em ResultadoOtimizacao
        quantidades_float = {k: float(v) for k, v in self._melhores_quantidades.items()}

        return ResultadoOtimizacao(
            quantidades_pizza=quantidades_float,
            lucro_total=round(self._melhor_lucro, 2),
            consumo_total=consumo_final,
            estoque_restante=estoque_restante
        )

    def otimizar_continua(self) -> ResultadoOtimizacao:
        """
        Resolve a programação linear relaxada (contínua) utilizando a enumeração analítica 
        de vértices da região viável em 2D.
        """
        # Representa retas na forma a*x + b*y = c
        # Linhas de não-negatividade
        linhas = [
            {"a": 1.0, "b": 0.0, "c": 0.0},  # x = 0
            {"a": 0.0, "b": 1.0, "c": 0.0}   # y = 0
        ]
        
        # Linhas limite dos ingredientes do estoque
        for ingrediente, total_estoque in self.estoque.ingredientes.items():
            a = self.receitas[0].consumo_ingredientes.get(ingrediente, 0.0)
            b = self.receitas[1].consumo_ingredientes.get(ingrediente, 0.0)
            if a > 0 or b > 0:
                linhas.append({"a": a, "b": b, "c": total_estoque})

        melhor_lucro = -1.0
        melhor_x = 0.0
        melhor_y = 0.0

        # Intersecciona todos os pares de restrições para obter os vértices do poliedro
        for i in range(len(linhas)):
            for j in range(i + 1, len(linhas)):
                vertice = self._interseccionar_linhas(linhas[i], linhas[j])
                if vertice is not None:
                    x, y = vertice
                    if self._e_viavel_continua(x, y):
                        lucro = (x * self.receitas[0].lucro_unitario + 
                                 y * self.receitas[1].lucro_unitario)
                        if lucro > melhor_lucro:
                            melhor_lucro = lucro
                            melhor_x = x
                            melhor_y = y

        # Corrige imprecisões menores que zero
        melhor_x = max(0.0, melhor_x)
        melhor_y = max(0.0, melhor_y)

        melhores_quantidades = {
            self.receitas[0].nome: melhor_x,
            self.receitas[1].nome: melhor_y
        }

        # Calcula o consumo final e as sobras
        consumo_final = {}
        for ingrediente in self.estoque.ingredientes:
            consumo_x = self.receitas[0].consumo_ingredientes.get(ingrediente, 0.0)
            consumo_y = self.receitas[1].consumo_ingredientes.get(ingrediente, 0.0)
            gasto = melhor_x * consumo_x + melhor_y * consumo_y
            consumo_final[ingrediente] = round(gasto, 6)

        estoque_restante = self._calcular_estoque_restante(consumo_final)

        return ResultadoOtimizacao(
            quantidades_pizza=melhores_quantidades,
            lucro_total=round(melhor_lucro, 2),
            consumo_total=consumo_final,
            estoque_restante=estoque_restante
        )

    def _buscar_solucao_discreta(
        self,
        indice_receita: int,
        lucro_acumulado: float,
        quantidades_atuais: Dict[str, int],
        estoque_atual: Dict[str, float]
    ) -> None:
        if indice_receita == len(self.receitas):
            if lucro_acumulado > self._melhor_lucro:
                self._melhor_lucro = lucro_acumulado
                self._melhores_quantidades = dict(quantidades_atuais)
            return

        receita = self.receitas[indice_receita]
        limite_producao = self._calcular_limite_producao_discreto(receita, estoque_atual)

        for quantidade in range(limite_producao + 1):
            viavel = True
            for ingrediente, consumo_unitario in receita.consumo_ingredientes.items():
                estoque_atual[ingrediente] -= quantidade * consumo_unitario
                if estoque_atual[ingrediente] < -1e-9:
                    viavel = False

            if viavel:
                quantidades_atuais[receita.nome] = quantidade
                self._buscar_solucao_discreta(
                    indice_receita=indice_receita + 1,
                    lucro_acumulado=lucro_acumulado + (quantidade * receita.lucro_unitario),
                    quantidades_atuais=quantidades_atuais,
                    estoque_atual=estoque_atual
                )

            for ingrediente, consumo_unitario in receita.consumo_ingredientes.items():
                estoque_atual[ingrediente] += quantidade * consumo_unitario

    def _interseccionar_linhas(self, l1: dict, l2: dict) -> Optional[Tuple[float, float]]:
        det = l1["a"] * l2["b"] - l2["a"] * l1["b"]
        if abs(det) < 1e-12:
            return None
        x = (l1["c"] * l2["b"] - l2["c"] * l1["b"]) / det
        y = (l1["a"] * l2["c"] - l2["a"] * l1["c"]) / det
        return x, y

    def _e_viavel_continua(self, x: float, y: float) -> bool:
        if x < -1e-9 or y < -1e-9:
            return False
        for ingrediente, total_estoque in self.estoque.ingredientes.items():
            consumo_x = self.receitas[0].consumo_ingredientes.get(ingrediente, 0.0)
            consumo_y = self.receitas[1].consumo_ingredientes.get(ingrediente, 0.0)
            consumido = x * consumo_x + y * consumo_y
            if consumido > total_estoque + 1e-9:
                return False
        return True

    def _calcular_limite_producao_discreto(self, receita: Receita, estoque_atual: Dict[str, float]) -> int:
        limites: List[int] = []
        for ingrediente, consumo_unitario in receita.consumo_ingredientes.items():
            if consumo_unitario > 0:
                estoque_disponivel = estoque_atual.get(ingrediente, 0.0)
                limite = int((estoque_disponivel + 1e-9) // consumo_unitario)
                limites.append(limite)
        return min(limites) if limites else 0

    def _calcular_consumo_final_discreto(self, quantidades: Dict[str, int]) -> Dict[str, float]:
        consumo = {ingrediente: 0.0 for ingrediente in self.estoque.ingredientes}
        for receita in self.receitas:
            quantidade = quantidades.get(receita.nome, 0)
            for ingrediente, consumo_unitario in receita.consumo_ingredientes.items():
                consumo[ingrediente] += quantidade * consumo_unitario
        return {ingrediente: round(valor, 3) for ingrediente, valor in consumo.items()}

    def _calcular_estoque_restante(self, consumo: Dict[str, float]) -> Dict[str, float]:
        restante = {}
        for ingrediente, total_estoque in self.estoque.ingredientes.items():
            gasto = consumo.get(ingrediente, 0.0)
            sobra = max(0.0, total_estoque - gasto)
            restante[ingrediente] = round(sobra, 4)
        return restante


class ApresentadorResultado:
    """
    Classe responsável por imprimir os resultados da otimização e o relatório de
    consumo de ingredientes no terminal com formatação amigável.
    """

    @staticmethod
    def exibir_relatorio(res_cont: ResultadoOtimizacao, res_int: ResultadoOtimizacao, estoque_inicial: Estoque, unidade: str = "kg") -> None:
        largura_linha = 78
        linha_dupla = "=" * largura_linha
        linha_simples = "-" * largura_linha

        print(linha_dupla)
        print("                        JOHN'S PIZZARIA - OTIMIZAÇÃO")
        print(linha_dupla)
        
        # 1. Tabela comparativa de produção
        print("\n[+] COMPARATIVO DE PRODUÇÃO OTIMIZADA:")
        header_p = f"  {'Sabor da Pizza':<22} | {'Solução Contínua':<22} | {'Solução Inteira':<22}"
        print(header_p)
        print(linha_simples)
        
        for pizza in res_cont.quantidades_pizza.keys():
            q_cont = res_cont.quantidades_pizza[pizza]
            q_int = res_int.quantidades_pizza[pizza]
            
            # Formatação de decimais limpos
            q_cont_str = f"{q_cont:.6f}".rstrip('0').rstrip(',') if not q_cont.is_integer() else f"{int(q_cont)}"
            q_int_str = f"{int(q_int)}"
            
            print(f"  {pizza:<22} | {q_cont_str:<22} | {q_int_str:<22}")
            
        print(linha_simples)
        lucro_c = f"R$ {res_cont.lucro_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        lucro_i = f"R$ {res_int.lucro_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        print(f"  {'LUCRO MÁXIMO':<22} | {lucro_c:<22} | {lucro_i:<22}")
        print(linha_dupla)
        
        # 2. Balanço detalhado do estoque
        print(f"\n[+] LIMITE DE PRODUÇÃO POR INGREDIENTE (Solução Contínua em {unidade.upper()}):")
        cabecalho = f"  {'Ingrediente':<12} | {'Estoque':<12} | {'Consumido':<12} | {'Sobras':<12} | {'Permite (Pizzas)':<16}"
        print(cabecalho)
        print(linha_simples)
        
        # Calcula o limite de pizzas permitidas de cada ingrediente
        limites = {}
        total_pizzas = sum(res_cont.quantidades_pizza.values())
        for ingrediente in estoque_inicial.ingredientes:
            consumido = res_cont.consumo_total.get(ingrediente, 0.0)
            if consumido > 0:
                limites[ingrediente] = total_pizzas * (estoque_inicial.ingredientes[ingrediente] / consumido)
            else:
                limites[ingrediente] = float('inf')
        
        menor_limite = min(limites.values()) if limites else float('inf')

        for ingrediente, total_inicial in estoque_inicial.ingredientes.items():
            consumido = res_cont.consumo_total.get(ingrediente, 0.0)
            sobra = res_cont.estoque_restante.get(ingrediente, 0.0)
            limite = limites[ingrediente]
            
            inicial_str = f"{total_inicial:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + f" {unidade}"
            consumido_str = f"{consumido:,.4f}".replace(",", "X").replace(".", ",").replace("X", ".") + f" {unidade}"
            sobra_str = f"{sobra:,.4f}".replace(",", "X").replace(".", ",").replace("X", ".") + f" {unidade}"
            
            if limite == float('inf'):
                limite_str = "Ilimitado"
            else:
                limite_str = f"{limite:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            
            # Marca se é o Recurso Crítico (consumido mais de 90% do estoque)
            e_critico = (total_inicial == 0) or (total_inicial > 0 and consumido >= 0.9 * total_inicial - 1e-9)
            marca_recurso = " (RECURSO CRÍTICO)" if e_critico else ""
            nome_exibicao = ingrediente.capitalize()
            
            print(f"  {nome_exibicao:<12} | {inicial_str:>12} | {consumido_str:>12} | {sobra_str:>12} | {limite_str:>16}{marca_recurso}")
            
        print("\n" + linha_dupla)


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="John's Pizzaria - Calculadora de Otimização")
    parser.add_argument("-u", "--unit", choices=["kg", "g"], default="kg", help="Unidade de medida (kg ou g, padrão: kg)")
    args = parser.parse_args()

    unidade = args.unit
    fator = 1000.0 if unidade == "g" else 1.0

    # 1. Configuração dos Dados do Estoque (valores base em kg multiplicados pelo fator de conversão)
    estoque_pizzaria = Estoque(
        ingredientes={
            "massa": 10.0 * fator,
            "queijo": 5.0 * fator,
            "molho": 4.0 * fator,
            "calabresa": 2.0 * fator
        }
    )

    # 2. Configuração das Receitas e Lucros
    receitas_pizzaria = [
        Receita(
            nome="Pizza de Muçarela",
            lucro_unitario=20.00,
            consumo_ingredientes={
                "massa": 0.5 * fator,
                "queijo": 0.3 * fator,
                "molho": 0.2 * fator,
                "calabresa": 0.0 * fator
            }
        ),
        Receita(
            nome="Pizza de Calabresa",
            lucro_unitario=25.00,
            consumo_ingredientes={
                "massa": 0.5 * fator,
                "queijo": 0.2 * fator,
                "molho": 0.2 * fator,
                "calabresa": 0.15 * fator
            }
        )
    ]

    # 3. Execução da Otimização nos dois modelos
    otimizador = OtimizadorProducao(receitas=receitas_pizzaria, estoque=estoque_pizzaria)
    resultado_cont = otimizador.otimizar_continua()
    resultado_int = otimizador.otimizar_inteira()

    # 4. Apresentação dos Resultados
    ApresentadorResultado.exibir_relatorio(resultado_cont, resultado_int, estoque_pizzaria, unidade=unidade)


if __name__ == "__main__":
    main()
