Endpoint triage collection — FIN-WS-014
=======================================
Contents:
  disk.vhd        disk image, one NTFS partition. Windows (admin PowerShell):
                  Mount-DiskImage -ImagePath "$PWD\disk.vhd" -Access ReadOnly
  MFT             raw $MFT extracted from the volume
  $J              USN change journal ($Extend\$UsnJrnl:$J), exported
                  by the collector (in PowerShell quote it: '.\$J')
  EDR_timeline.csv  EDR events for the incident window

The malware was timestomped to blend in. Establish the real execution
time, find the persistence, and recover the dropped config (flag).

The EDR sensor was stopped shortly after execution, so the timeline
is incomplete. The volume is the source of truth.
