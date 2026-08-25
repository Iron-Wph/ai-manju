param(
    [Parameter(Mandatory = $true)][string]$Text,
    [Parameter(Mandatory = $true)][string]$OutputPath,
    [string]$Voice = "Microsoft Huihui Desktop",
    [int]$Rate = 1,
    [ValidateRange(0, 100)][int]$Volume = 92
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Speech
$synth = [System.Speech.Synthesis.SpeechSynthesizer]::new()
try {
    $synth.SelectVoice($Voice)
    $synth.Rate = $Rate
    $synth.Volume = $Volume
    $synth.SetOutputToWaveFile($OutputPath)
    $synth.Speak($Text)
}
finally {
    $synth.Dispose()
}
