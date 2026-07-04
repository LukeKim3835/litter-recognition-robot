from datetime import datetime
import csv
import os

class Logger:
    def __init__(self):
        # Define CSV file and headers.
        self.csv_file = "system_data.csv"
        self.stats_file = "statistics.csv"
        self.headers = ["timestamp", "classification", "confidence", "litter_count", "inference_time", "depth_time", "robotics_time"]
        self.stats_headers = ["total_litter_count", "average_inference_time", "average_depth_time", "average_robotics_time", "average_processing_time", "average_confidence"]
        self.log_interval = 50  # Number of frames between file writes.
        self.frame_count = 0  # Number of frames received since the previous file write.

        # TODO: Log detection frequency per class (e.g., plastic bottle detected 40%, paper detected 30%).

        self.averages = {}
        # Check if the statistics file exists and load existing data.
        if os.path.exists(self.stats_file):
            self.load_existing_stats()
        else:
            self.total_litter_count = 0
            for header in self.stats_headers:
                self.averages[header] = 0.0
        
        self._initialise_csv()


    def load_existing_stats(self):
         with open(self.stats_file, mode='r') as file:
            reader = csv.DictReader(file)
            # Assume there's only one row with the latest stats.
            for row in reader:
                # Assign the values from the CSV to the variables.
                self.total_litter_count = float(row['total_litter_count'])
                for header in self.stats_headers:
                    self.averages[header] = float(row[header])

                break
        
    def _initialise_csv(self):
        # Make the file and write the headers to it if it doesn't already exist.
        try:
            with open(self.csv_file, "x", newline='') as file:
                writer = csv.writer(file)
                writer.writerow(self.headers)  # Write headers.
        except FileExistsError:
            pass


    def log_csv(self, data):
        self.frame_count += 1

        with open(self.csv_file, "a", newline='') as file:
            data['timestamp'] = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            writer = csv.DictWriter(file, fieldnames=self.headers)
            writer.writerow(data)
        
        if self.frame_count == 50:
            self.write_stats(data)
        elif self.frame_count > 50:
            self.frame_count = 0

    def update_stats(self, data):
        for datum in data:
            try:
                if datum in self.headers and "average_" + datum in list(self.averages.keys()):
                    average = self.averages["average_" + datum]
                    average *= self.total_litter_count
                    average += data[datum] 
                    average /= self.total_litter_count + 1
                    self.averages["average_" + datum] = average
            except Exception:
                print("error in logger")


        self.averages["average_processing_time"] = self.averages["average_depth_time"] + \
            self.averages["average_inference_time"] + self.averages["average_robotics_time"]
        self.total_litter_count += 1

    def write_stats(self, data):
        self.update_stats(data)

        with open(self.stats_file, mode="w", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.stats_headers)
            writer.writeheader()
            new_stats = {}
            new_stats["total_litter_count"] = self.total_litter_count
            new_stats.update(self.averages)
            writer.writerow(new_stats)

        print(f"Statistics saved to {self.stats_file}")


    def get_headers(self):
        return self.headers

    def get_averages(self):
        return self.averages
    
    def get_total_litter_count(self):
        return self.total_litter_count