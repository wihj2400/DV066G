# Assignment 2 - Trustworthy AI Engineering

### Reflections

We ran all the tests approximately 15 times, and they all passed every time.
This suggests that the model and judge performed consistently in these particular tests.

Passing the tests, however, does not guarantee that the model is always correct.
LLMs can produce different answers depending on the prompt and other factors.

A limitation in these tests is also that the model being tested and the judge are one and the same.
This means that the judge may share the same weaknesses as the model it evaluates, which means that it is possible for the judge to accept an incorrect answer as being correct.

The tests also do not cover a very wide range of examples.
A variety of different prompts, and using a different model as the judge, could provide a more complete evaluation.

These tests show that when you test LLMs you need to consider that you not only test whether the produced answer is correct, but also how consistent and reliable the models are.