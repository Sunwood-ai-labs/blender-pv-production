"""Assemble the 16-bit sequence using the verified r06 grade and timed title."""
import argparse
from pathlib import Path
import struct
import subprocess


def ffmpeg_subtitles_filter(ass: Path) -> str:
    # ffmpeg's subtitles filter uses ':' as an option separator. Escape the drive colon.
    escaped = ass.resolve().as_posix().replace(":", r"\:")
    escaped = escaped.replace("'", r"\'")
    return f"subtitles='{escaped}'"


def animation_filter(title):
    return (
        "[0:v]format=gbrp16le,split=2[base][highs];"
        "[highs]scale=480:270,curves=all='0/0 .55/0 .77/.12 1/.75',gblur=sigma=4,"
        "scale=1920:1080,format=gbrp16le[soft];"
        "[base][soft]blend=all_mode=addition:all_opacity=.075,"
        "curves=all='0/0 .09/.069 .50/.49 .91/.90 1/.975',vignette=PI/13,noise=alls=1:allf=t,"
        f"{ffmpeg_subtitles_filter(title)},scale=out_color_matrix=bt709,format=yuv420p[film]"
    )


def r06_graph():
    graph = animation_filter(Path(__file__).with_name("title.ass"))
    graph = graph.replace('[0:v]format=gbrp16le,split', (
        "[0:v]format=gbrp16le,"
        "curves=all='0/0 .08/.043 .21/.154 .47/.455 .73/.751 .9/.904 1/.985',"
        "split[graded][crop_in];"
        "[crop_in]crop=1728:972:96:54,scale=1920:1080:flags=lanczos,format=gbrp16le[cropped];"
        "[graded][cropped]blend=all_expr='if(between(T,10,12.999)+gte(T,15.5),B,A)',split"
    ))
    graph = graph.replace('scale=out_color_matrix=bt709,format=yuv420p[film]', (
        "format=gbrp,"
        "huesaturation=colors=c+b:saturation=-.12:enable='not(between(t,2,3)+between(t,13.5,15.5))',"
        "huesaturation=colors=c+b:saturation=-.27:enable='between(t,5.5,7.25)',"
        "scale=out_color_matrix=bt709,format=yuv420p[film]"
    ))
    # The opening grade must arrive smoothly at the forward light cue.
    graph = graph.replace('[base][soft]blend', (
        "[base]split[standard][opening];"
        "[opening]curves=all='0/0 .13/.019 .34/.077 .61/.20 .83/.42 1/.72'[dark];"
        "[standard][dark]blend=all_expr='if(gte(T,2),A,A+(B-A)*max(0,min(1,(2-T)/.28))"
        "*(1-.83*exp(-pow((X/W-(.18+.33*T)+.19*(Y/H-.5))/.077,2))))'[revealed];"
        "[revealed][soft]blend"
    ))
    return graph


def assemble(frames, audio, output, copy_audio):
    for index in range(600):
        path = frames / f"frame-{index:04}.png"
        with path.open("rb") as source:
            header = source.read(26)
        if (len(header) != 26 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR"
                or struct.unpack(">II", header[16:24]) != (1920, 1080) or header[24] != 16):
            raise ValueError(f"Expected a 1920x1080 16-bit PNG: {path}")
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_suffix(".partial.mp4")
    if partial.exists():
        raise FileExistsError(f"Previous partial export exists: {partial}")
    sound = ["-c:a", "copy"] if copy_audio else [
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000", "-c:a", "aac", "-b:a", "192k"]
    subprocess.run([
        "ffmpeg", "-n", "-v", "error", "-nostdin", "-filter_complex_threads", "4",
        "-framerate", "30", "-i", str(frames / "frame-%04d.png"), "-i", str(audio),
        "-filter_complex", r06_graph(), "-map", "[film]", "-map", "1:a:0", *sound,
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
        "-t", "20", str(partial),
    ], check=True, timeout=300)
    partial.replace(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("frames", "audio", "out"):
        parser.add_argument(f"--{option}", type=Path, required=True)
    parser.add_argument("--copy-audio", action="store_true", help="Copy an existing 20-second AAC score")
    args = parser.parse_args()
    assemble(args.frames, args.audio, args.out, args.copy_audio)
