// OCR de PDF escaneado com o Vision do macOS. Compilado e chamado por ocr_pdf_to_md.sh.
// Uso: ocr_pdf <arquivo.pdf> <lang> [primeira] [ultima]
// Saída (stdout): JSONL, uma página por linha: {page, lines:[{t,x0,x1,y,h}]} (coords normalizadas, y do topo).
import Foundation
import PDFKit
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count >= 3, let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else {
    FileHandle.standardError.write("uso: ocr_pdf.swift <pdf> <lang> [ini] [fim]\n".data(using: .utf8)!)
    exit(1)
}
let lang = args[2]
let first = args.count > 3 ? Int(args[3])! : 1
let last = args.count > 4 ? Int(args[4])! : doc.pageCount

for n in first...last {
    autoreleasepool {
        guard let page = doc.page(at: n - 1) else { return }
        let box = page.bounds(for: .mediaBox)
        let scale: CGFloat = 3.0  // 72 dpi * 3 ≈ 216 dpi, acima dos 150 ppi do scan
        let w = Int(box.width * scale), h = Int(box.height * scale)
        guard let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                                  space: CGColorSpaceCreateDeviceGray(),
                                  bitmapInfo: CGImageAlphaInfo.none.rawValue) else { return }
        ctx.setFillColor(gray: 1, alpha: 1)
        ctx.fill(CGRect(x: 0, y: 0, width: w, height: h))
        ctx.scaleBy(x: scale, y: scale)
        page.draw(with: .mediaBox, to: ctx)
        guard let img = ctx.makeImage() else { return }

        let req = VNRecognizeTextRequest()
        req.recognitionLevel = .accurate
        req.recognitionLanguages = [lang]
        req.usesLanguageCorrection = true
        try? VNImageRequestHandler(cgImage: img, options: [:]).perform([req])
        var out: [[String: Any]] = []
        for o in req.results ?? [] {
            guard let c = o.topCandidates(1).first else { continue }
            let b = o.boundingBox
            out.append(["t": c.string, "x0": b.minX, "x1": b.maxX, "y": 1 - b.maxY, "h": b.height])
        }
        let data = try! JSONSerialization.data(withJSONObject: ["page": n, "lines": out])
        print(String(data: data, encoding: .utf8)!)
        fflush(stdout)
    }
}
