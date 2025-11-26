import sys
import urllib.parse
import json
import random
from datetime import datetime
import csv


class MovieSorter:
    def __init__(self):
        self.movies = []
        self.movie_data = {}  # Store movie title -> IMDb data
        self.comparison_count = 0
        self.current_sorted = []  # Track partially sorted list
        self.current_index = 0  # Track current position in sorting

    def load_movies_from_csv(self, filename):
        """Load movies from IMDb exported CSV file"""
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                headers = reader.fieldnames

                # Try to find relevant columns
                title_column = None
                imdb_id_column = None
                year_column = None

                for header in headers:
                    header_lower = header.lower()
                    if any(keyword in header_lower for keyword in ['title', 'name']) and not title_column:
                        title_column = header
                    elif any(keyword in header_lower for keyword in ['const', 'id', 'imdb']) and not imdb_id_column:
                        imdb_id_column = header
                    elif any(keyword in header_lower for keyword in ['year', 'date']) and not year_column:
                        year_column = header

                if not title_column:
                    print("Available columns:", headers)
                    title_column = input("Enter the column name for movie titles: ")

                for row in reader:
                    title = row.get(title_column, '').strip()
                    if title:
                        self.movies.append(title)

                        # Store additional data
                        movie_info = {'title': title}

                        if imdb_id_column and row.get(imdb_id_column):
                            movie_info['imdb_id'] = row[imdb_id_column].strip()

                        if year_column and row.get(year_column):
                            movie_info['year'] = row[year_column].strip()

                        self.movie_data[title] = movie_info

                print(f"Loaded {len(self.movies)} movies from {filename}")

                # Randomize the order
                print("Randomizing movie order for fair comparison...")
                random.shuffle(self.movies)

        except FileNotFoundError:
            print(f"File '{filename}' not found.")
            return False
        except Exception as e:
            print(f"Error reading file: {e}")
            return False

        return len(self.movies) > 0

    def manual_input_movies(self):
        """Allow user to manually input movie titles"""
        print("Enter movie titles (press Enter twice to finish):")
        while True:
            title = input("Movie title: ").strip()
            if not title:
                break
            self.movies.append(title)
            # Initialize movie data for manual entries
            self.movie_data[title] = {'title': title}

        print(f"Added {len(self.movies)} movies")

        # Randomize the order
        if len(self.movies) > 1:
            print("Randomizing movie order for fair comparison...")
            random.shuffle(self.movies)

    def save_results(self, filename):
        """Save sorted results to a file"""
        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("Rank,Movie Title,Year,IMDb ID\n")
                for i, movie in enumerate(self.movies, 1):
                    movie_info = self.movie_data.get(movie, {})
                    year = movie_info.get('year', '')
                    imdb_id = movie_info.get('imdb_id', '')
                    file.write(f"{i},{movie},{year},{imdb_id}\n")
            print(f"\nResults saved to {filename}")
        except Exception as e:
            print(f"Error saving file: {e}")

    def get_imdb_url(self, movie_title):
        """Generate IMDb URL for a movie"""
        movie_info = self.movie_data.get(movie_title, {})

        # If we have the IMDb ID from the CSV, use it directly
        if 'imdb_id' in movie_info:
            imdb_id = movie_info['imdb_id']
            if imdb_id.startswith('tt'):
                return f"https://www.imdb.com/title/{imdb_id}/"
            else:
                return f"https://www.imdb.com/title/tt{imdb_id}/"

        # Otherwise, create a search URL
        search_query = urllib.parse.quote(movie_title)
        return f"https://www.imdb.com/find?q={search_query}&s=tt&ttype=ft"

    def compare_movies(self, movie1, movie2):
        """Ask user to compare two movies with IMDb links"""
        self.comparison_count += 1
        print(f"\n{'=' * 60}")
        print(f"Comparison #{self.comparison_count}")
        print(f"{'=' * 60}")

        # Movie 1 info
        print(f"1. {movie1}")
        movie1_info = self.movie_data.get(movie1, {})
        if 'year' in movie1_info:
            print(f"   Year: {movie1_info['year']}")
        print(f"   IMDb: {self.get_imdb_url(movie1)}")

        print()

        # Movie 2 info
        print(f"2. {movie2}")
        movie2_info = self.movie_data.get(movie2, {})
        if 'year' in movie2_info:
            print(f"   Year: {movie2_info['year']}")
        print(f"   IMDb: {self.get_imdb_url(movie2)}")

        print(f"\n{'-' * 60}")

        # Ask if user wants to save progress after every 10 comparisons
        if self.comparison_count % 100 == 0 and self.comparison_count > 0:
            self.save_progress()
            # save_choice = input("\nSave progress? (y/n/q to quit): ").strip().lower()
            # if save_choice == 'q':
            #     self.save_progress()
            #     print("Progress saved. Exiting...")
            #     sys.exit(0)
            # elif save_choice == 'y':
            #     self.save_progress()

        while True:
            choice = input("Which movie do you prefer? (1/2, or 's' to save): ").strip().lower()
            if choice == '1':
                return -1  # movie1 comes before movie2
            elif choice == '2':
                return 1  # movie2 comes before movie1
            elif choice == 's':
                self.save_progress()
                print("Progress saved! Continuing...")
            else:
                print("Please enter 1, 2, or 's' to save")

    def binary_search_position(self, sorted_list, item):
        """Find the correct position to insert item using binary search with user comparisons"""
        left, right = 0, len(sorted_list)

        while left < right:
            mid = (left + right) // 2
            comparison = self.compare_movies(item, sorted_list[mid])

            if comparison <= 0:  # item should come before or equal to mid
                right = mid
            else:  # item should come after mid
                left = mid + 1

        return left

    def binary_insertion_sort(self):
        """Sort movies using binary insertion sort with user comparisons"""
        if len(self.movies) <= 1:
            return

        print(f"\nStarting to sort {len(self.movies)} movies...")
        print("You'll be asked to compare movies to determine your preference order.")
        print("Type 's' during any comparison to save progress, or it auto-saves every 10 comparisons.")

        # Initialize or resume sorting
        if not self.current_sorted:
            self.current_sorted = [self.movies[0]]  # First movie is trivially sorted
            self.current_index = 1

        for i in range(self.current_index, len(self.movies)):
            current_movie = self.movies[i]
            print(f"\nProcessing movie {i + 1}/{len(self.movies)}: {current_movie}")

            # Find the correct position using binary search
            position = self.binary_search_position(self.current_sorted, current_movie)

            # Insert the movie at the found position
            self.current_sorted.insert(position, current_movie)
            self.current_index = i + 1

            # Show current progress
            print(f"\nCurrent ranking (top {min(10, len(self.current_sorted))}):")
            for j, movie in enumerate(self.current_sorted[:10]):
                print(f"  {j + 1:2d}. {movie}")
            if len(self.current_sorted) > 10:
                print(f"     ... and {len(self.current_sorted) - 10} more")

        self.movies = self.current_sorted

    def display_results(self):
        """Display the final sorted list"""
        print(f"\n{'=' * 50}")
        print("FINAL MOVIE RANKING")
        print(f"{'=' * 50}")
        print(f"Total comparisons made: {self.comparison_count}")
        print()

        for i, movie in enumerate(self.movies, 1):
            print(f"{i:2d}. {movie}")

    def save_progress(self, filename=None):
        """Save current progress to a JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"movie_sort_progress_{timestamp}.json"

        progress_data = {
            'movies': self.movies,
            'movie_data': self.movie_data,
            'comparison_count': self.comparison_count,
            'current_sorted': self.current_sorted,
            'current_index': self.current_index,
            'timestamp': datetime.now().isoformat()
        }

        try:
            with open(filename, 'w', encoding='utf-8') as file:
                json.dump(progress_data, file, indent=2, ensure_ascii=False)
            print(f"Progress saved to {filename}")
            return filename
        except Exception as e:
            print(f"Error saving progress: {e}")
            return None

    def load_progress(self, filename):
        """Load progress from a JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as file:
                progress_data = json.load(file)

            self.movies = progress_data.get('movies', [])
            self.movie_data = progress_data.get('movie_data', {})
            self.comparison_count = progress_data.get('comparison_count', 0)
            self.current_sorted = progress_data.get('current_sorted', [])
            self.current_index = progress_data.get('current_index', 0)

            print(f"Progress loaded from {filename}")
            print(f"Resuming from movie {self.current_index + 1}/{len(self.movies)}")
            print(f"Comparisons made so far: {self.comparison_count}")
            return True

        except FileNotFoundError:
            print(f"Progress file '{filename}' not found.")
            return False
        except Exception as e:
            print(f"Error loading progress: {e}")
            return False


def main():
    sorter = MovieSorter()

    print("IMDb Movie List Sorter")
    print("=" * 30)

    # Check if user wants to resume from a previous session
    print("Do you want to:")
    print("1. Start a new sorting session")
    print("2. Resume from a saved progress file")

    resume_choice = input("Choose option (1/2): ").strip()

    if resume_choice == '2':
        progress_file = input("Enter progress filename: ").strip()
        if sorter.load_progress(progress_file):
            # Skip to sorting
            pass
        else:
            print("Starting new session instead...")
            resume_choice = '1'

    if resume_choice == '1':
        # Load movies
        print("\nHow would you like to input your movies?")
        print("1. Load from CSV file (IMDb export)")
        print("2. Enter manually")

        while True:
            choice = input("Choose option (1/2): ").strip()
            if choice == '1':
                filename = input("Enter CSV filename: ").strip()
                if sorter.load_movies_from_csv(filename):
                    break
                else:
                    continue
            elif choice == '2':
                sorter.manual_input_movies()
                break
            else:
                print("Please enter 1 or 2")

    if len(sorter.movies) == 0:
        print("No movies to sort!")
        return

    if len(sorter.movies) == 1:
        print("Only one movie in the list!")
        sorter.display_results()
        return

    # Show current state
    if sorter.current_index > 0:
        print(f"\nResuming sort of {len(sorter.movies)} movies.")
        print(f"Progress: {sorter.current_index}/{len(sorter.movies)} movies processed")
    else:
        print(f"\nReady to sort {len(sorter.movies)} movies.")
        estimated_comparisons = len(sorter.movies) * (len(sorter.movies).bit_length() - 1)
        print(f"This will require approximately {estimated_comparisons} comparisons.")

    print("\nTips:")
    print("- Type 's' during any comparison to save progress")
    print("- Progress auto-saves every 10 comparisons")
    print("- You can quit anytime and resume later")

    if input("\nContinue? (y/n): ").lower().startswith('y'):
        try:
            sorter.binary_insertion_sort()
            sorter.display_results()

            # Save final progress
            sorter.save_progress("final_movie_ranking.json")

            # Option to save results as CSV
            if input("\nSave results to CSV file? (y/n): ").lower().startswith('y'):
                filename = input("Enter filename (default: sorted_movies.csv): ").strip()
                if not filename:
                    filename = "sorted_movies.csv"
                sorter.save_results(filename)

        except KeyboardInterrupt:
            print("\n\nSorting interrupted by user.")
            sorter.save_progress()
            print("Progress saved. You can resume later!")

    print("\nThank you for using the Movie Sorter!")


if __name__ == "__main__":
    main()

    # Episode VI, Death Note (duplicated?), Swap Ocean's Elevens, Iron Man (duplicated?), Robin Hood (duplicated?),
    # Battlestar Galactica (duplicated), John Wick 3, Hamlet (duplicated), Daredevil (duplicated), Red Son (duplicated),
    # The Punisher (duplicated), Constantine (duplicated), RoboCop (duplicated), Godzilla (duplicated), Much Ado About
    # Nothing (duplicated), The Italian Job (duplicated), Dune (not Part One. Put in wrong place), The Gentlemen
    # (duplicated), Beauty and the Beast (duplicated), The Flash (duplicated), Fantastic Four (duplicated), Wonder Woman
    # (duplicated), Total Recall (duplicated), Sense and Sensibility (duplicated), Battlestar Galactica (duplicated),
    # Justice League (duplicated), Get Smart (duplicated), Star Trek (duplicated), Solaris (was thinking of something
    # else?), Persuasion (duplicated)


    # Distribution: mean = 0, sigma^2 = 5
    # <-4    0.0368 -> 34.1136
    #-4<-3   0.053  -> 49.131
    #-3<-2   0.0957 -> 88.7139
    #-2<-1   0.1418
    #-1<0    0.1726
