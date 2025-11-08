/*
 * Play Onsets with Audio Triggers
 * 
 * Sonifies onset data from a CSV file using click sounds.
 * Make sure SuperCollider server is booted before running: s.boot;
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

// Define a simple click/beep synth
SynthDef(\click, {
	arg freq=1000, amp=0.3, dur=0.05;
	var sig = SinOsc.ar(freq) * EnvGen.kr(Env.perc(0.01, dur), doneAction: 2);
	Out.ar(0, sig ! 2 * amp);
}).add;

// Create a pitch pattern for variety
~pitches = Pseq([100, 800, 400], inf).asStream;

// Create a Tdef that plays through onsets with audio
Tdef(\playOnsets, {
	onsets.do { |onset, i|
		// Print to post window
		"Onset %: time = % s, duration = % s".format(
			onset.index,
			onset.time.round(0.001),
			onset.duration.round(0.001)
		).postln;

		// Trigger a click sound at this onset
		Synth(\click, [
			\freq, ~pitches.next,
			\amp, 0.2,
			\dur, 0.05
		]);

		// Wait until next onset
		onset.duration.round(0.001).wait;
	};

	"\nFinished playing all onsets!".postln;
});

// Wait briefly for SynthDef to load, then start playback
fork {
	0.1.wait;
	Tdef(\playOnsets).play;
	"Tdef playing!".postln;
};
)

/*
 * Playback Controls:
 * 
 * s.boot;                         // Boot server first (if not running)
 * Tdef(\playOnsets).play;         // Start playback
 * Tdef(\playOnsets).stop;         // Stop playback
 * Tdef(\playOnsets).reset.play;   // Reset and play again
 * 
 * Customization:
 * Adjust \freq, \amp, or \dur parameters in the Synth call above
 * Modify ~pitches pattern for different melodic sequences
 */
