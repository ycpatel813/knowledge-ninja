Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$form=New-Object System.Windows.Forms.Form
$form.Text='KN Demo Calculator'; $form.Name='KN Demo Calculator'; $form.Width=520; $form.Height=410; $form.StartPosition='CenterScreen'; $form.BackColor=[Drawing.Color]::FromArgb(16,25,45); $form.ForeColor=[Drawing.Color]::White
$form.Font=New-Object Drawing.Font('Segoe UI',15)
function Label($text,$x,$y,$w){$l=New-Object Windows.Forms.Label; $l.Text=$text; $l.Left=$x;$l.Top=$y;$l.Width=$w;$l.Height=35;$form.Controls.Add($l)}
Label 'Knowledge Ninja | Test Calculator' 20 16 480
Label 'First number' 20 75 200
$a=New-Object Windows.Forms.TextBox; $a.Name='FirstNumber'; $a.AccessibleName='First number'; $a.Left=240;$a.Top=75;$a.Width=210;$form.Controls.Add($a)
Label 'Second number' 20 130 200
$b=New-Object Windows.Forms.TextBox; $b.Name='SecondNumber'; $b.AccessibleName='Second number'; $b.Left=240;$b.Top=130;$b.Width=210;$form.Controls.Add($b)
$add=New-Object Windows.Forms.Button; $add.Text='Add'; $add.AccessibleName='Add'; $add.Left=22;$add.Top=191;$add.Width=200;$add.Height=54;$add.BackColor=[Drawing.Color]::FromArgb(21,130,103);$form.Controls.Add($add)
$result=New-Object Windows.Forms.Label; $result.Text='Result: waiting'; $result.Name='Result'; $result.AccessibleName='Result'; $result.Left=23;$result.Top=275;$result.Width=455;$result.Height=65; $result.Font=New-Object Drawing.Font('Segoe UI',25,[Drawing.FontStyle]::Bold);$form.Controls.Add($result)
$add.Add_Click({$n1=0.0;$n2=0.0;if([double]::TryParse($a.Text,[ref]$n1) -and [double]::TryParse($b.Text,[ref]$n2)){$result.Text='Result: '+($n1+$n2); $result.AccessibleName=$result.Text; $result.Refresh(); $bitmap=New-Object Drawing.Bitmap($form.Width,$form.Height); $form.DrawToBitmap($bitmap,[Drawing.Rectangle]::new(0,0,$form.Width,$form.Height));$bitmap.Save((Join-Path $PSScriptRoot 'calculator-result.png'));$bitmap.Dispose()}})
$form.Add_Shown({$form.Activate();$a.Focus();$bitmap=New-Object Drawing.Bitmap($form.Width,$form.Height);$form.DrawToBitmap($bitmap,[Drawing.Rectangle]::new(0,0,$form.Width,$form.Height));$bitmap.Save((Join-Path $PSScriptRoot 'calculator-start.png'));$bitmap.Dispose()})
[void]$form.ShowDialog()
