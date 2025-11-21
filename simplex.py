import numpy as np
import numpy.typing as npt
from tablepp import TablePP
from fractions import Fraction


class InfactibleError(ValueError):
	pass


class Simplex:
    def __init__(
        self,
        variables: list[str],
        costes: list[Fraction],
        coef_tec: list[list[Fraction]],
        recs: list[Fraction],
        base: list[str],
    ):
        """
        Construccion del metodo del Simplex, en forma ya estandar, y con la base inicial escogida
        :param variables: Nombres de las variables
        :param costes: Costes, en orden, de las variables
        :param coef_tec: Matriz de coeficientes tecnologicos
        :param recs: Vector de recursos
        :param base: Base inicial
        """
        self.variables: list[str] = list(variables)  # lista de variables
        self.base: list[str] = list(base)  # base actual
        self.costes: npt.NDArray[np.object_] = np.array(
            costes, dtype=object
        )  # vector de costos
        self.coef_tec: npt.NDArray[np.object_] = np.array(
            coef_tec, dtype=object
        )  # matriz de coefs tecnologicos
        self.recs: npt.NDArray[np.object_] = np.array(
            recs, dtype=object
        )  # vector de recursos

        # comprobar que las variables de la base son validas
        for v in self.base:
            if v not in self.variables:
                raise ValueError("La base tiene variables invalidas")

        # comprobar que la base es de la longitud correcta
        if len(self.base) != self.coef_tec.shape[0]:
            raise ValueError("La base no tiene la longitud correcta")

        # generacion de costes basicos basicos
        self.costes_basicos: npt.NDArray[np.object_] = np.array(
            [self.costes[self.variables.index(v)] for v in self.base], dtype=object
        )

        # generacion de costes marginales
        cost_marg = []
        for var in self.variables:
            if var in self.base:
                # coste marginal 0 para vars de la base
                cost_marg.append(Fraction())
            else:
                cost_marg.append(
                    # c'j = cj - Yn * cb
                    self._costo_var(var)
                    - self.coef_tec[:, self._index_var(var)].dot(self.costes_basicos)
                )
        self.costes_marginales: npt.NDArray[np.object_] = np.array(
            cost_marg, dtype=object
        )

    def _funcion_objetivo(self) -> Fraction:
        return self.recs.dot(self.costes_basicos)

    def _index_var(self, var: str) -> int:
        return self.variables.index(var)

    def es_optimo(self) -> bool:
        for cm in self.costes_marginales:
            if cm > 0:
                return False
        return True

    def _costo_var(self, var: str) -> Fraction:
        return self.costes[self._index_var(var)]

    def ciclar_base(self) -> list[str]:
        """
        Supuesto que haya una base mejor (exists c in c' tq c > 0), cicla de forma automatica
        la base a la primera mejor que encuentre. No se preocupa de ciclos. Devuelve la nueva y vieja
        variable.
        """
        # seleccionar var de entrada
        coste_marginal_optimo: Fraction = max(self.costes_marginales)
        index_entrada = -1
        for i in range(len(self.costes_marginales)):
            if self.costes_marginales[i] == coste_marginal_optimo:
                index_entrada = i
                break
        else:
            raise ValueError(
                "No se ha encontrado el coste marginal optimo, lo que no deberia pasar"
            )
        var_entrada: str = self.variables[index_entrada]

        # ver las posible variables de salida
        # esquema de los elementos: [index,fraccion],
        candidatos: list[tuple[int, Fraction]] = [
            (
                i,
                self.recs[i] / self.coef_tec[i, index_entrada],
            )
            for i in range(self.coef_tec.shape[0])
            if self.coef_tec[i, index_entrada] > 0
        ]
        if not candidatos:
            raise InfactibleError("Solucion no factible")
        min_frac = min([cand[1] for cand in candidatos])
        index_salida = -1
        for i, cand in enumerate(candidatos):
            if cand[1] == min_frac:
                index_salida = cand[0]
                break
        else:
            raise ValueError(
                "No se ha encontrado variable para sacar, lo que no deberia pasar de esta forma"
            )
        var_salida = self.base[index_salida]

        # Proceso de Gauss
        # normalizar el pivote
        pivote = self.coef_tec[index_salida, index_entrada]
        self.coef_tec[index_salida] *= Fraction(1, pivote)
        self.recs[index_salida] *= Fraction(
            1, pivote
        )
        # ceros en la columna
        for i in range(self.coef_tec.shape[0]):
            if i == index_salida:
                continue
            self.coef_tec[i] -= (
                self.coef_tec[index_salida] * self.coef_tec[i, index_entrada]
            )
            self.recs[i] -= self.recs[index_salida] * self.coef_tec[i, index_entrada]
        
		# cero en el coste marginal
        self.costes_marginales -= self.coef_tec[index_salida] * self.costes_marginales[index_entrada]
        
		# cambio de base
        self.base[index_salida] = var_entrada
        
		# cambio de coste basico
        self.costes_basicos[index_salida] = self.costes[index_entrada]

        return [var_entrada, var_salida]
    
    def resolver(self) -> None:
        ...

    def print(self) -> None:
        """
        Impresion de la tabla del simplex.
        """
        data = [
            ["cb", "xb"] + self.variables + ["RHS"],
        ]
        for i in range(self.coef_tec.shape[0]):
            row = [str(self.costes_basicos[i]), self.base[i]]
            row += [str(x) for x in self.coef_tec[i]]
            row.append(str(self.recs[i]))
            data.append(row)
        last_row = ["", "c'j"]
        last_row += [str(x) for x in self.costes_marginales]
        last_row.append(f"z - ({self._funcion_objetivo()})")
        data.append(last_row)

        table = TablePP(data)
        table.print(
            hlines=[0, self.coef_tec.shape[0]],
            vlines=[0, 1, self.coef_tec.shape[1] + 1],
            padding=1,
        )
