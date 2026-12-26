from agent import run_agent


while True:

    question = input("\nYou: ")

    if question.strip().lower() == "exit":
        break

    answer = run_agent(question)

    print("\nDigital Twin:", answer)