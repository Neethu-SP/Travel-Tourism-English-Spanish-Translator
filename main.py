"""Command-line interface for the travel and tourism translator."""

from pathlib import Path
from translator import TravelTranslator


def main():
    dataset_path = Path(__file__).with_name("travel_dataset.csv")
    translator = TravelTranslator(dataset_path)
    history = []

    print("=" * 48)
    print(" ENGLISH TO SPANISH - TRAVEL TRANSLATOR")
    print("=" * 48)
    print(f"Loaded {len(translator.data)} bilingual examples.\n")

    while True:
        print("\n1. Translate a sentence")
        print("2. View translation history")
        print("3. Exit")
        choice = input("Choose an option (1-3): ").strip()

        if choice == "1":
            english = input("Enter an English travel sentence: ").strip()
            if not english:
                print("Please enter a sentence.")
                continue

            spanish = translator.translate(english)
            if spanish is None:
                print("Sorry, I can't translate that sentence yet.")
                print("Try a travel sentence from the dataset or a supported pattern.")
                history.append((english, None))
            else:
                print("Spanish:", spanish)
                history.append((english, spanish))

        elif choice == "2":
            if not history:
                print("No translations yet.")
                continue
            print("\n--- Translation History ---")
            for number, (english, spanish) in enumerate(history, start=1):
                print(f"{number}. English: {english}")
                print("   Spanish:", spanish if spanish else "Not supported yet")

        elif choice == "3":
            print("Thank you for using the Travel Translator. ¡Buen viaje!")
            break

        else:
            print("Invalid choice. Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
