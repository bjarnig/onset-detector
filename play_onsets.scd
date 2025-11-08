/*
 * Play Onsets from CSV File
 * 
 * Loads onset data from a CSV file and prints timing information.
 * Update csvPath below to match your CSV file location.
 */

(
// Configure CSV path
var csvPath = "~/Dev/onset-detector/onsets.csv".standardizePath;
var data = CSVFileReader.read(csvPath, true, true);
var onsets = [];

"Reading CSV from: %".format(csvPath).postln;
"Total rows (including header): %".format(data.size).postln;

// Parse CSV data (skip header row)
data[1..].do { |row, i|
	var index, timeSeconds, sampleIndex, duration;

	// Show first few rows for debugging
	if (i < 3) {
		"Row %: %".format(i, row).postln;
	};

	// Parse columns
	index = row[0].asInteger;
	timeSeconds = row[1].asFloat;
	sampleIndex = row[2].asInteger;
	duration = row[3].asFloat;

	onsets = onsets.add((
		index: index,
		time: timeSeconds,
		sample: sampleIndex,
		duration: duration
	));
};

"Loaded % onsets from CSV".format(onsets.size).postln;

// Create a Tdef that iterates through onsets
Tdef(\playOnsets, {
	onsets.do { |onset, i|
		"Onset %: time = % s, duration = % s, sample = %".format(
			onset.index,
			onset.time.round(0.001),
			onset.duration.round(0.001),
			onset.sample
		).postln;

		0.1.wait;
	};

	"\nFinished playing all onsets!".postln;
}).play;

"Tdef created. Run: Tdef(\\playOnsets).play".postln;
)

/*
 * Playback Controls:
 * 
 * Tdef(\playOnsets).play;         // Start playback
 * Tdef(\playOnsets).stop;         // Stop playback
 * Tdef(\playOnsets).reset.play;   // Reset and play again
 */
