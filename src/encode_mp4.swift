// Encode numbered PNG frames + one WAV into a browser-friendly MP4
// (H.264 video, AAC audio, moov atom at the front) with macOS AVFoundation.
// No ffmpeg needed. Called by src/readme_video.py:
//
//   swift src/encode_mp4.swift <frames_dir> <fps> <audio.wav> <out.mp4>
//
// Frames must be named frame_00000.png, frame_00001.png, ... and all have the
// same size (even width and height).

import AVFoundation
import CoreGraphics
import Foundation
import ImageIO

func fail(_ msg: String) -> Never {
    FileHandle.standardError.write((msg + "\n").data(using: .utf8)!)
    exit(1)
}

let args = CommandLine.arguments
guard args.count == 5, let fps = Int32(args[2]) else {
    fail("usage: swift encode_mp4.swift <frames_dir> <fps> <audio.wav> <out.mp4>")
}
let framesDir = URL(fileURLWithPath: args[1])
let audioURL = URL(fileURLWithPath: args[3])
let outURL = URL(fileURLWithPath: args[4])
try? FileManager.default.removeItem(at: outURL)

let frameFiles = (try? FileManager.default.contentsOfDirectory(atPath: framesDir.path))?
    .filter { $0.hasPrefix("frame_") && $0.hasSuffix(".png") }.sorted() ?? []
if frameFiles.isEmpty { fail("no frame_*.png in \(framesDir.path)") }

func loadImage(_ name: String) -> CGImage {
    let url = framesDir.appendingPathComponent(name)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let img = CGImageSourceCreateImageAtIndex(src, 0, nil) else { fail("cannot read \(name)") }
    return img
}

let first = loadImage(frameFiles[0])
let width = first.width, height = first.height

guard let writer = try? AVAssetWriter(outputURL: outURL, fileType: .mp4) else { fail("cannot create writer") }
writer.shouldOptimizeForNetworkUse = true   // "faststart": playable while downloading

let videoIn = AVAssetWriterInput(mediaType: .video, outputSettings: [
    AVVideoCodecKey: AVVideoCodecType.h264,
    AVVideoWidthKey: width,
    AVVideoHeightKey: height,
    AVVideoCompressionPropertiesKey: [
        AVVideoAverageBitRateKey: 1_500_000,
        AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel,
        AVVideoMaxKeyFrameIntervalKey: Int(fps),
    ],
])
videoIn.expectsMediaDataInRealTime = false
let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: videoIn, sourcePixelBufferAttributes: [
    kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32ARGB,
    kCVPixelBufferWidthKey as String: width,
    kCVPixelBufferHeightKey as String: height,
])
writer.add(videoIn)

// ---- audio: read the WAV as 16-bit PCM, encode to AAC ----------------------
let asset = AVURLAsset(url: audioURL)
let sem = DispatchSemaphore(value: 0)
var audioTrack: AVAssetTrack?
var audioRate = 48000.0
Task {
    audioTrack = try? await asset.loadTracks(withMediaType: .audio).first
    if let t = audioTrack, let fmt = try? await t.load(.formatDescriptions).first,
       let asbd = CMAudioFormatDescriptionGetStreamBasicDescription(fmt) {
        audioRate = asbd.pointee.mSampleRate
    }
    sem.signal()
}
sem.wait()
guard let track = audioTrack, let reader = try? AVAssetReader(asset: asset) else { fail("cannot read \(audioURL.path)") }
let readerOut = AVAssetReaderTrackOutput(track: track, outputSettings: [
    AVFormatIDKey: kAudioFormatLinearPCM,
    AVLinearPCMBitDepthKey: 16,
    AVLinearPCMIsFloatKey: false,
    AVLinearPCMIsBigEndianKey: false,
    AVLinearPCMIsNonInterleaved: false,
])
reader.add(readerOut)
let audioIn = AVAssetWriterInput(mediaType: .audio, outputSettings: [
    AVFormatIDKey: kAudioFormatMPEG4AAC,
    AVSampleRateKey: audioRate,
    AVNumberOfChannelsKey: 1,
    AVEncoderBitRateKey: 192_000,
])
audioIn.expectsMediaDataInRealTime = false
writer.add(audioIn)

guard writer.startWriting(), reader.startReading() else {
    fail("start failed: \(String(describing: writer.error ?? reader.error))")
}
writer.startSession(atSourceTime: .zero)

func pixelBuffer(_ img: CGImage) -> CVPixelBuffer {
    var pb: CVPixelBuffer?
    guard let pool = adaptor.pixelBufferPool else { fail("no pixel buffer pool") }
    CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pb)
    guard let buf = pb else { fail("no pixel buffer") }
    CVPixelBufferLockBaseAddress(buf, [])
    let ctx = CGContext(data: CVPixelBufferGetBaseAddress(buf), width: width, height: height,
                        bitsPerComponent: 8, bytesPerRow: CVPixelBufferGetBytesPerRow(buf),
                        space: CGColorSpaceCreateDeviceRGB(),
                        bitmapInfo: CGImageAlphaInfo.noneSkipFirst.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: width, height: height))
    CVPixelBufferUnlockBaseAddress(buf, [])
    return buf
}

let group = DispatchGroup()
group.enter()
var frameIndex = 0
videoIn.requestMediaDataWhenReady(on: DispatchQueue(label: "video")) {
    while videoIn.isReadyForMoreMediaData {
        if frameIndex >= frameFiles.count {
            videoIn.markAsFinished()
            group.leave()
            return
        }
        let img = frameIndex == 0 ? first : loadImage(frameFiles[frameIndex])
        if !adaptor.append(pixelBuffer(img), withPresentationTime: CMTime(value: CMTimeValue(frameIndex), timescale: fps)) {
            fail("video append failed: \(String(describing: writer.error))")
        }
        frameIndex += 1
    }
}
group.enter()
audioIn.requestMediaDataWhenReady(on: DispatchQueue(label: "audio")) {
    while audioIn.isReadyForMoreMediaData {
        guard let sb = readerOut.copyNextSampleBuffer() else {
            audioIn.markAsFinished()
            group.leave()
            return
        }
        if !audioIn.append(sb) { fail("audio append failed: \(String(describing: writer.error))") }
    }
}
group.wait()
writer.endSession(atSourceTime: CMTime(value: CMTimeValue(frameFiles.count), timescale: fps))
let done = DispatchSemaphore(value: 0)
writer.finishWriting { done.signal() }
done.wait()
if writer.status != .completed { fail("writing failed: \(String(describing: writer.error))") }
print("wrote \(outURL.path): \(frameFiles.count) frames at \(fps) fps, \(width)x\(height), AAC \(Int(audioRate)) Hz")
