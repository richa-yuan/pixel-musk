// Optional helper (macOS Vision): generate a grayscale person mask.
// Usage: swift tools/vision_mask.swift reference/elon-musk-colorado-2022.jpg /tmp/mask-raw.png
// NOTE: Vision returns a 1512x2016 mask for the 907x1197 reference. The committed
// reference/person-mask-907x1197.png is that output resized to 907x1197.
import Foundation
import Vision
import AppKit
import CoreImage

let args = CommandLine.arguments
guard args.count >= 3 else { fputs("usage: input output\n", stderr); exit(1) }
let inURL = URL(fileURLWithPath: args[1])
let outURL = URL(fileURLWithPath: args[2])
guard let ns = NSImage(contentsOf: inURL), let cg = ns.cgImage(forProposedRect: nil, context: nil, hints: nil) else { exit(2) }
let req = VNGeneratePersonSegmentationRequest()
req.qualityLevel = .accurate
req.outputPixelFormat = kCVPixelFormatType_OneComponent8
let handler = VNImageRequestHandler(cgImage: cg, options: [:])
try handler.perform([req])
guard let obs = req.results?.first else { print("no mask"); exit(3) }
let pb = obs.pixelBuffer
CVPixelBufferLockBaseAddress(pb, .readOnly)
let w = CVPixelBufferGetWidth(pb), h = CVPixelBufferGetHeight(pb)
let row = CVPixelBufferGetBytesPerRow(pb)
let base = CVPixelBufferGetBaseAddress(pb)!.assumingMemoryBound(to: UInt8.self)
var bytes = [UInt8](repeating: 0, count: w*h)
for y in 0..<h { for x in 0..<w { bytes[y*w+x] = base[y*row+x] } }
CVPixelBufferUnlockBaseAddress(pb, .readOnly)
let provider = CGDataProvider(data: Data(bytes) as CFData)!
let out = CGImage(width: w, height: h, bitsPerComponent: 8, bitsPerPixel: 8, bytesPerRow: w, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGBitmapInfo(rawValue: 0), provider: provider, decode: nil, shouldInterpolate: true, intent: .defaultIntent)!
let rep = NSBitmapImageRep(cgImage: out)
try rep.representation(using: .png, properties: [:])!.write(to: outURL)
print("mask \(w)x\(h) -> \(outURL.path)")
