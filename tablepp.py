class TablePP:
	def __init__(self, data: list[list]):
		self.data: list[list] = data
		self.nrows = len(data)
		if not self.nrows:
			raise ValueError("Data is empty")

		self.ncols = len(data[0])
		for row in data:
			if len(row) != self.ncols:
				raise ValueError("Table data must be matrix-like sized")

	def print(self, hlines: list[int]|None = None, vlines: list[int]|None = None, padding: int = 0):
		if not hlines:
			hlines = []
		if not vlines:
			vlines = []

		spaces = self._read_max_lengths(padding=padding)

		width = sum(spaces) + self.ncols - 1

		for i in range(self.nrows):
			for j in range(self.ncols):
				print(self._center(self.data[i][j],spaces[j]),end="")
				if j in vlines and j != self.ncols-1:
					print("|",end="")
				else:
					print(" ",end="")
			print()
			if i in hlines and i != self.nrows-1:
				print("-"*width)

	def _read_max_lengths(self, padding: int = 0) -> list[int]:
		res = []
		for col in range(self.ncols):
			res.append(max([self._max_length([self.data[i][col] for i in range(self.nrows)])])+2*padding)
		return res

	@staticmethod
	def _center(text: str, size: int) -> str:
		if size < len(text):
			raise ValueError("Size too small for the text")
		extra: int = size - len(text)
		left, right = (extra // 2), extra // 2 + (extra % 2)
		return " " * left + text + " " * right

	@staticmethod
	def _max_length(arr: list, /, padding: int = 0) -> int:
		return max([len(str(x)) for x in arr]) + 2*padding
