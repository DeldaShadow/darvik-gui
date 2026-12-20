$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
$parent = Get-Process -Id ([int]$env:DARVIK_PARENT)
$engine = New-Object System.Speech.Recognition.SpeechRecognitionEngine
try {
    $words = New-Object System.Speech.Recognition.Choices
    $words.Add([string[]]@('stop','please stop','stop speaking','stop listening','stop working','be quiet','go to sleep'))
    $builder = New-Object System.Speech.Recognition.GrammarBuilder
    $builder.Culture = $engine.RecognizerInfo.Culture
    $builder.Append($words)
    $engine.LoadGrammar([System.Speech.Recognition.Grammar]::new($builder))
    $engine.SetInputToDefaultAudioDevice()
    $engine.EndSilenceTimeout = [TimeSpan]::FromMilliseconds(220)
    [Console]::WriteLine('ready')
    while (!$parent.HasExited) {
        $hit = $engine.Recognize([TimeSpan]::FromSeconds(2))
        if ($hit -and $hit.Confidence -ge 0.78) { [Console]::WriteLine('stop') }
    }
} finally { $engine.Dispose() }
