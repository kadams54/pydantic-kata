# Kata Pydantic

This repository is meant as an interactive way to discover the [Pydantic](https://docs.pydantic.dev/latest/) library.

This kata is not meant as a puzzle or a test, but instead as a guided tour through useful Pydantic and Python features.

## Structure of this kata

This kata is separated into multiple parts that increasingly dive into deeper Pydantic concepts.

The earlier parts are standard Pydantic features expected to be used in day-to-day work while the later ones are advanced features for more specific use cases.

To introduce these different concepts, we have a suite of mostly red tests that you're supposed to toggle to green.
Most of the tests come with a docstring explaining how it can be turned green with some potential gotchas / alternate implementations.

### Rules

There are exactly two rules in this kata:

1. **You cannot change the test code**
2. You must use Pydantic features to make the tests go green

## Running the kata

Make targets for all parts are provided :

-   `make part_zero`
-   `make part_one`
-   `make part_two`
-   `make part_three`
-   `make part_four`
-   `make part_five`
-   `make all_parts`

Because Part Four builds up Part One, the Makefile will run the tests for both to ensure no regression happened.

## Are you stuck?

If you're stuck and unsure how to proceed further, there's a `sample_solutions.zip` file at the root of the project that you could peek into.

Of course, looking up all the solutions beforehand defeats the purpose of a learning exercise, so it's recommended to use this sparingly.
