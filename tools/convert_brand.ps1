[System.Threading.Thread]::CurrentThread.CurrentCulture   = [System.Globalization.CultureInfo]::InvariantCulture
[System.Threading.Thread]::CurrentThread.CurrentUICulture = [System.Globalization.CultureInfo]::InvariantCulture

Add-Type -AssemblyName PresentationCore, PresentationFramework, WindowsBase, System.Xml

$svgPath = 'C:\SAPDevelop\Git\Personnel\HomeAssistant\projets\ha-suno-music\tools\suno_logo.svg'
$outDir  = 'C:\SAPDevelop\Git\Personnel\HomeAssistant\projets\ha-suno-music\custom_components\suno_music\brand'

# Source SVG dimensions
$srcW = 606.0
$srcH = 149.0

function Render-SvgToPng {
    param([string]$svg, [string]$out, [int]$width, [int]$height, [double]$padFrac = 0.08)

    [xml]$xmlDoc = Get-Content $svg -Raw

    # Compute inner dimensions preserving aspect ratio
    $innerW = $width  * (1 - 2*$padFrac)
    $innerH = $innerW * $srcH / $srcW
    if ($innerH -gt $height * (1 - 2*$padFrac)) {
        $innerH = $height * (1 - 2*$padFrac)
        $innerW = $innerH * $srcW / $srcH
    }
    $offX   = ($width  - $innerW) / 2.0
    $offY   = ($height - $innerH) / 2.0
    $scaleX = $innerW / $srcW
    $scaleY = $innerH / $srcH

    $dv = New-Object System.Windows.Media.DrawingVisual
    $dc = $dv.RenderOpen()

    $brush = New-Object System.Windows.Media.SolidColorBrush([System.Windows.Media.Colors]::Black)

    # Push a single transform for the whole logo
    $tg = New-Object System.Windows.Media.TransformGroup
    $tg.Children.Add((New-Object System.Windows.Media.TranslateTransform($offX, $offY)))
    $tg.Children.Add((New-Object System.Windows.Media.ScaleTransform($scaleX, $scaleY, 0, 0)))
    # Correct order: scale first, then translate
    $tg2 = New-Object System.Windows.Media.TransformGroup
    $tg2.Children.Add((New-Object System.Windows.Media.ScaleTransform($scaleX, $scaleY, 0, 0)))
    $tg2.Children.Add((New-Object System.Windows.Media.TranslateTransform($offX, $offY)))

    $dc.PushTransform($tg2)

    $g = $xmlDoc.DocumentElement.SelectSingleNode('g')
    foreach ($pathNode in $g.ChildNodes) {
        if ($pathNode.Name -ne 'path') { continue }
        $d = $pathNode.GetAttribute('d')
        $geom = [System.Windows.Media.Geometry]::Parse($d)
        $dc.DrawGeometry($brush, $null, $geom)
    }

    $dc.Pop()
    $dc.Close()

    $bmp = New-Object System.Windows.Media.Imaging.RenderTargetBitmap(
        $width, $height, 96, 96,
        [System.Windows.Media.PixelFormats]::Pbgra32
    )
    $bmp.Render($dv)

    $encoder = New-Object System.Windows.Media.Imaging.PngBitmapEncoder
    $encoder.Frames.Add([System.Windows.Media.Imaging.BitmapFrame]::Create($bmp))

    $stream = [System.IO.File]::OpenWrite($out)
    $encoder.Save($stream)
    $stream.Close()
    Write-Host "  Written: $out  ($($width)x$($height))"
}

Render-SvgToPng $svgPath "$outDir\icon.png"    256  256
Render-SvgToPng $svgPath "$outDir\icon@2x.png" 512  512
Render-SvgToPng $svgPath "$outDir\logo.png"    512  128
Render-SvgToPng $svgPath "$outDir\logo@2x.png" 1024 256

Write-Host "Done."
