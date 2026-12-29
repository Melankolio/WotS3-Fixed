# bgmloop: loop points for the music of Way of the Samurai 3 (PC)

Adds the Vorbis comment `LOOPDEFS=start,end` to the music of `Sound.bra` and rebuilds the archive (offsets, sizes, CRC32 of the headers and table). The game loops a piece when both values are set.

## How the silences are found

Each Ogg is decoded, and the first and last samples above a threshold (-60 dBFS by default) are kept. `start` is the end of the silence at the beginning (about 60 to 70 ms on the 11 pieces), `end` is the end of the last audible sound (the end of the file on the 11 pieces: they have no silence at the end). At the end of the piece, playback goes back to `start`.

## Use

```
bgmloop.exe -list Sound.bra                 # only analyse, nothing is written
bgmloop.exe Sound.bra                       # writes Sound_loop.bra (the 11 default pieces)
bgmloop.exe -o out.bra -only S3_M06_Map_Village,S3_M23_UI_Titlescreen Sound.bra
bgmloop.exe -all Sound.bra                  # every .ogg of the archive
bgmloop.exe -thr -50 Sound.bra              # less strict silence threshold
bgmloop.exe -full Sound.bra                 # ignore silences: 0 -> end
```

The original archive is never changed. Make a copy of the `Sound.bra` of the game before replacing it with `Sound_loop.bra`, renamed. The output is checked: every entry is read again, with its size and CRC.

## Build

`go build` (Go 1.22 or later, needs `github.com/jfreymuth/oggvorbis`). From another system: `GOOS=windows GOARCH=amd64 go build`.
