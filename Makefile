part_zero:
	poetry install
	poetry run pytest -vvx test/part_0
part_one:
	poetry install
	poetry run pytest -vvx test/part_1
part_two:
	poetry install
	poetry run pytest -vvx test/part_2
part_three:
	poetry install
	poetry run pytest -vvx test/part_3
part_four:
	poetry install
	poetry run pytest -vvx test/part_1 test/part_4
part_five:
	poetry install
	poetry run pytest -vvx test/part_5

all_parts:
	poetry install
	poetry run pytest -vvx
