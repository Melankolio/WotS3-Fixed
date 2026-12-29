// bgmloop - adds LOOPDEFS (loop points) to the music of Sound.bra of Way of the Samurai 3 (PC)
// and rebuilds the archive (sizes, offsets, CRC32 and table updated).
package main

import (
	"bytes"
	"compress/flate"
	"encoding/binary"
	"flag"
	"fmt"
	"hash/crc32"
	"io"
	"math"
	"os"
	"path/filepath"
	"sort"
	"strings"

	"github.com/jfreymuth/oggvorbis"
)

var defaultTargets = []string{
	"S3_M19_Battle_Normal", "S3_M20_Battle_Boss", "S3_M21_Battle_Last",
	"S3_M05_Map_Battlearea", "S3_M07_Map_Castle", "S3_M08_Map_Town",
	"S3_M06_Map_Village", "S3_M22_UI_Menu", "S3_M09_Map_Fort",
	"S3_M10_Map_Way", "S3_M11_Time_Night",
}

type entry struct {
	dummy   uint64
	z, s    uint32 // z = header (16) + compressed data; s = size once decompressed
	flags   uint16
	off     uint32
	rawName []byte
	name    string
}

// ---------- Ogg ----------
var crcT [256]uint32

func init() {
	for i := range crcT {
		r := uint32(i) << 24
		for k := 0; k < 8; k++ {
			if r&0x80000000 != 0 {
				r = (r << 1) ^ 0x04c11db7
			} else {
				r <<= 1
			}
		}
		crcT[i] = r
	}
}
func oggCRC(b []byte) uint32 {
	var c uint32
	for _, x := range b {
		c = (c << 8) ^ crcT[byte(c>>24)^x]
	}
	return c
}

type page struct {
	ht   byte
	gp   int64
	ser  uint32
	seq  uint32
	segs []byte
	data []byte
}

func parsePages(b []byte) ([]page, error) {
	var ps []page
	for p := 0; p < len(b); {
		if p+27 > len(b) || string(b[p:p+4]) != "OggS" {
			return nil, fmt.Errorf("invalid Ogg page at offset %d", p)
		}
		n := int(b[p+26])
		segs := b[p+27 : p+27+n]
		sz := 0
		for _, s := range segs {
			sz += int(s)
		}
		ds := p + 27 + n
		if ds+sz > len(b) {
			return nil, fmt.Errorf("truncated page")
		}
		ps = append(ps, page{b[p+5], int64(binary.LittleEndian.Uint64(b[p+6:])),
			binary.LittleEndian.Uint32(b[p+14:]), binary.LittleEndian.Uint32(b[p+18:]),
			segs, b[ds : ds+sz]})
		p = ds + sz
	}
	return ps, nil
}
func buildPage(ht byte, gp int64, ser, seq uint32, segs, data []byte) []byte {
	h := make([]byte, 27, 27+len(segs)+len(data))
	copy(h, "OggS")
	h[5] = ht
	binary.LittleEndian.PutUint64(h[6:], uint64(gp))
	binary.LittleEndian.PutUint32(h[14:], ser)
	binary.LittleEndian.PutUint32(h[18:], seq)
	h[26] = byte(len(segs))
	h = append(h, segs...)
	h = append(h, data...)
	binary.LittleEndian.PutUint32(h[22:], oggCRC(h))
	return h
}
func lace(n int) []byte {
	l := bytes.Repeat([]byte{255}, n/255)
	return append(l, byte(n%255))
}

// setLoopDefs adds or replaces LOOPDEFS=start,end in the Vorbis comment.
func setLoopDefs(ogg []byte, start, end int64) ([]byte, error) {
	ps, err := parsePages(ogg)
	if err != nil {
		return nil, err
	}
	var pk [][]byte
	var cur []byte
	hp := 0
	for i, p := range ps {
		o := 0
		for _, l := range p.segs {
			cur = append(cur, p.data[o:o+int(l)]...)
			o += int(l)
			if l < 255 {
				pk = append(pk, cur)
				cur = nil
			}
		}
		if len(pk) >= 3 && len(cur) == 0 {
			hp = i + 1
			break
		}
	}
	if hp == 0 {
		return nil, fmt.Errorf("Vorbis headers not found")
	}
	ident, comm, setup := pk[0], pk[1], pk[2]
	if len(comm) < 11 || string(comm[:7]) != "\x03vorbis" {
		return nil, fmt.Errorf("invalid comment packet")
	}
	vl := int(binary.LittleEndian.Uint32(comm[7:]))
	vendor := comm[11 : 11+vl]
	q := 11 + vl
	n := int(binary.LittleEndian.Uint32(comm[q:]))
	q += 4
	var cm [][]byte
	for i := 0; i < n; i++ {
		l := int(binary.LittleEndian.Uint32(comm[q:]))
		c := comm[q+4 : q+4+l]
		q += 4 + l
		if !strings.HasPrefix(strings.ToUpper(string(c)), "LOOPDEFS=") {
			cm = append(cm, c)
		}
	}
	cm = append(cm, []byte(fmt.Sprintf("LOOPDEFS=%d,%d", start, end)))
	nc := []byte("\x03vorbis")
	nc = binary.LittleEndian.AppendUint32(nc, uint32(len(vendor)))
	nc = append(nc, vendor...)
	nc = binary.LittleEndian.AppendUint32(nc, uint32(len(cm)))
	for _, c := range cm {
		nc = binary.LittleEndian.AppendUint32(nc, uint32(len(c)))
		nc = append(nc, c...)
	}
	nc = append(nc, 1)
	ser := ps[0].ser
	out := buildPage(0x02, 0, ser, 0, lace(len(ident)), ident)
	seq := uint32(1)
	segs := append(lace(len(nc)), lace(len(setup))...)
	data := append(append([]byte{}, nc...), setup...)
	first := true
	for len(segs) > 0 {
		k := len(segs)
		if k > 255 {
			k = 255
		}
		part := segs[:k]
		segs = segs[k:]
		sz := 0
		for _, s := range part {
			sz += int(s)
		}
		ht := byte(1)
		if first {
			ht = 0
		}
		gp := int64(-1)
		if len(segs) == 0 {
			gp = 0
		}
		out = append(out, buildPage(ht, gp, ser, seq, part, data[:sz])...)
		data = data[sz:]
		seq++
		first = false
	}
	for _, p := range ps[hp:] {
		out = append(out, buildPage(p.ht, p.gp, ser, seq, p.segs, p.data)...)
		seq++
	}
	return out, nil
}

// analysis: start and end of the audible part (in samples per channel)
type analysis struct {
	total, first, last int64
	rate, ch           int
}

func analyze(ogg []byte, thrDB float64) (analysis, error) {
	pcm, f, err := oggvorbis.ReadAll(bytes.NewReader(ogg))
	if err != nil {
		return analysis{}, err
	}
	ch := f.Channels
	total := int64(len(pcm) / ch)
	thr := float32(math.Pow(10, thrDB/20))
	first, last := int64(-1), int64(-1)
	for i := int64(0); i < total; i++ {
		for c := 0; c < ch; c++ {
			v := pcm[int(i)*ch+c]
			if v > thr || v < -thr {
				if first < 0 {
					first = i
				}
				last = i
				break
			}
		}
	}
	if first < 0 {
		first, last = 0, total-1
	}
	return analysis{total, first, last + 1, f.SampleRate, ch}, nil
}

// ---------- BRA ----------
func readBRA(b []byte) (info uint32, ents []entry, err error) {
	if len(b) < 16 || string(b[:4]) != "PDA\x00" {
		return 0, nil, fmt.Errorf("not a PDA archive")
	}
	info = binary.LittleEndian.Uint32(b[8:])
	n := int(binary.LittleEndian.Uint32(b[12:]))
	p := int(info)
	for i := 0; i < n; i++ {
		e := entry{dummy: binary.LittleEndian.Uint64(b[p:]), z: binary.LittleEndian.Uint32(b[p+8:]),
			s: binary.LittleEndian.Uint32(b[p+12:])}
		nl := int(binary.LittleEndian.Uint16(b[p+16:]))
		e.flags = binary.LittleEndian.Uint16(b[p+18:])
		e.off = binary.LittleEndian.Uint32(b[p+20:])
		e.rawName = b[p+24 : p+24+nl]
		e.name = string(bytes.SplitN(e.rawName, []byte{0}, 2)[0])
		p += 24 + nl
		ents = append(ents, e)
	}
	return info, ents, nil
}

func inflate(d []byte) ([]byte, error) {
	return io.ReadAll(flate.NewReader(bytes.NewReader(d)))
}

func main() {
	thr := flag.Float64("thr", -60, "silence threshold in dBFS")
	out := flag.String("o", "", "output archive (default: <name>_loop.bra)")
	list := flag.Bool("list", false, "only analyse, write nothing")
	all := flag.Bool("all", false, "all the .ogg files of the archive instead of the 11 default pieces")
	only := flag.String("only", "", "names to process, separated by commas (without .ogg)")
	full := flag.Bool("full", false, "ignore silences: loop from 0 to the end of the file")
	flag.Usage = func() {
		fmt.Fprintf(os.Stderr, "usage: bgmloop [options] Sound.bra\n")
		flag.PrintDefaults()
	}
	flag.Parse()
	if flag.NArg() != 1 {
		flag.Usage()
		os.Exit(2)
	}
	in := flag.Arg(0)
	b, err := os.ReadFile(in)
	check(err)
	info, ents, err := readBRA(b)
	check(err)

	want := map[string]bool{}
	if *only != "" {
		for _, n := range strings.Split(*only, ",") {
			want[strings.ToLower(strings.TrimSuffix(strings.TrimSpace(n), ".ogg"))] = true
		}
	} else if !*all {
		for _, n := range defaultTargets {
			want[strings.ToLower(n)] = true
		}
	}
	isTarget := func(name string) bool {
		base := strings.ToLower(strings.TrimSuffix(filepath.Base(strings.ReplaceAll(name, "\\", "/")), ".ogg"))
		if !strings.HasSuffix(strings.ToLower(name), ".ogg") {
			return false
		}
		return *all && *only == "" || want[base]
	}

	type newData struct {
		hdr, data []byte
		s, z      uint32
	}
	repl := map[int]newData{}
	fmt.Printf("%-28s %9s %9s %9s %7s %7s\n", "file", "total", "start", "end", "head ms", "tail ms")
	for i, e := range ents {
		if !isTarget(e.name) {
			continue
		}
		hdr := b[e.off : e.off+16]
		comp := b[e.off+16 : e.off+e.z]
		raw, err := inflate(comp)
		if err != nil || uint32(len(raw)) != e.s || crc32.ChecksumIEEE(raw) != binary.LittleEndian.Uint32(hdr[8:]) {
			fmt.Printf("%-28s SKIPPED: wrong decompression or CRC (%v)\n", filepath.Base(e.name), err)
			continue
		}
		a, err := analyze(raw, *thr)
		if err != nil {
			fmt.Printf("%-28s SKIPPED: cannot decode Vorbis (%v)\n", filepath.Base(e.name), err)
			continue
		}
		start, end := a.first, a.last
		if *full {
			start, end = 0, a.total
		}
		fmt.Printf("%-28s %9d %9d %9d %7.0f %7.0f\n", strings.TrimSuffix(filepath.Base(strings.ReplaceAll(e.name, "\\", "/")), ".ogg"),
			a.total, start, end, 1000*float64(start)/float64(a.rate), 1000*float64(a.total-end)/float64(a.rate))
		if *list {
			continue
		}
		nr, err := setLoopDefs(raw, start, end)
		check(err)
		var cb bytes.Buffer
		w, _ := flate.NewWriter(&cb, flate.BestCompression)
		w.Write(nr)
		w.Close()
		h := make([]byte, 16)
		binary.LittleEndian.PutUint32(h[0:], uint32(len(nr)))
		binary.LittleEndian.PutUint32(h[4:], uint32(cb.Len()))
		binary.LittleEndian.PutUint32(h[8:], crc32.ChecksumIEEE(nr))
		copy(h[12:], hdr[12:])
		repl[i] = newData{h, cb.Bytes(), uint32(len(nr)), uint32(cb.Len() + 16)}
	}
	if *list || len(repl) == 0 {
		if len(repl) == 0 && !*list {
			fmt.Println("nothing to change")
		}
		return
	}

	// rebuild: entries written in the order of the original offsets
	order := make([]int, len(ents))
	for i := range order {
		order[i] = i
	}
	sort.Slice(order, func(x, y int) bool { return ents[order[x]].off < ents[order[y]].off })
	ob := make([]byte, 16, len(b)+len(repl)*1024)
	copy(ob, b[:16])
	newOff := make([]uint32, len(ents))
	newZ := make([]uint32, len(ents))
	newS := make([]uint32, len(ents))
	pos := uint32(16)
	for _, i := range order {
		e := ents[i]
		newOff[i] = pos
		if r, ok := repl[i]; ok {
			ob = append(ob, r.hdr...)
			ob = append(ob, r.data...)
			newZ[i], newS[i] = r.z, r.s
		} else {
			ob = append(ob, b[e.off:e.off+e.z]...)
			newZ[i], newS[i] = e.z, e.s
		}
		pos += newZ[i]
	}
	binary.LittleEndian.PutUint32(ob[8:], uint32(len(ob)))
	_ = info
	for i, e := range ents {
		t := make([]byte, 24)
		binary.LittleEndian.PutUint64(t[0:], e.dummy)
		binary.LittleEndian.PutUint32(t[8:], newZ[i])
		binary.LittleEndian.PutUint32(t[12:], newS[i])
		binary.LittleEndian.PutUint16(t[16:], uint16(len(e.rawName)))
		binary.LittleEndian.PutUint16(t[18:], e.flags)
		binary.LittleEndian.PutUint32(t[20:], newOff[i])
		ob = append(ob, t...)
		ob = append(ob, e.rawName...)
	}
	dst := *out
	if dst == "" {
		ext := filepath.Ext(in)
		dst = strings.TrimSuffix(in, ext) + "_loop" + ext
	}
	if abs1, _ := filepath.Abs(dst); abs1 == mustAbs(in) {
		check(fmt.Errorf("the output must not overwrite the input"))
	}
	// check: read everything again
	_, e2, err := readBRA(ob)
	check(err)
	for i, e := range e2 {
		d, err := inflate(ob[e.off+16 : e.off+e.z])
		okcrc := err == nil && uint32(len(d)) == e.s && crc32.ChecksumIEEE(d) == binary.LittleEndian.Uint32(ob[e.off+8:])
		if !okcrc && !strings.HasSuffix(strings.ToLower(e2[i].name), ".l") {
			// entries that are not compressed (SIZE==ZSIZE) do not go through inflate
			if e.z-16 != e.s {
				check(fmt.Errorf("check failed: %s", e.name))
			}
		}
	}
	check(os.WriteFile(dst, ob, 0o644))
	fmt.Printf("\n%d file(s) changed -> %s (%d bytes, original %d)\n", len(repl), dst, len(ob), len(b))
}

func mustAbs(p string) string { a, _ := filepath.Abs(p); return a }
func check(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}
