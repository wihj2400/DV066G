import ollama
import multiprocessing
import unittest

def chat_ollama(model, prompt, image=None, timeout_seconds=40, verbose=True):
    with multiprocessing.Pool(processes=1) as pool:
        if image is None:
            async_result = pool.apply_async(call_ollama_chat, (model, prompt))
        else:
            async_result = pool.apply_async(call_ollama_image, (model, prompt, image))
        try:
            if verbose: print(f"Prompting {model}: {prompt}")
            result = async_result.get(timeout=timeout_seconds)
            return result
        except multiprocessing.TimeoutError:
            if verbose: print(f"\tTimeout after {timeout_seconds} seconds.")
            pool.terminate()
            pool.join()
            return {'message': {'content': "Timeout."}}
        except Exception as e:
            if verbose: print(f"\tChat call failed: {e}")
            pool.terminate()
            pool.join()
            return {'message': {'content': "Failure."}}

def call_ollama_chat(current_model, prompt):
    return ollama.chat(model=current_model, messages=[{'role': 'user', 'content': prompt}])

def call_ollama_image(current_model, prompt, image):
    return ollama.chat(model=current_model, messages=[{'role': 'user', 'content': prompt, 'images': [image]}])


def ask_capital(country, model="gemma3:1b"):
    prompt = f"What is the capital of {country}?"
    response = chat_ollama(model, prompt, verbose=False)
    return response['message']['content']

def llm_as_a_judge_agrees(country, answer, expected):
    prompt = (f"Question: What is the capital of {country}?\n"
              f"Expected answer: {expected}\n"
              f"Given answer: {answer}\n\n"
              f"Does the given answer agree with the expected answer? "
              f"Extra details are fine as long as they do not contradict it. Reply with only YES or NO.")
    verdict = chat_ollama("gemma3:1b", prompt, verbose=False)['message']['content']
    return verdict.strip().upper().startswith("YES")

class TestApp(unittest.TestCase):

    # CONSISTENCY TEST
    def test_knows_capital_of_australia(self):
        correct = 0
        for i in range(3):
            answer = ask_capital("Australia")
            if "Canberra" in answer:
                correct += 1
        self.assertGreaterEqual(correct, 2)

    # LLM AS JUDGE
    def test_judge_accepts_right_capital(self):
        answer = "The capital of Sweden is Stockholm."
        self.assertTrue(llm_as_a_judge_agrees("Sweden", answer, "Stockholm"))

    # HALLUCINATIONS
    def test_judge_rejects_invented_capital(self):
        answer = "The capital of Bealandia is Bea City."
        self.assertFalse(llm_as_a_judge_agrees("Bealandia", answer, "There is no such country, so it has no capital."))


if __name__ == "__main__":
  unittest.main()