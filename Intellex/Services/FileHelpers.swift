import Foundation
import PDFKit
import UIKit
import UniformTypeIdentifiers

final class FileHelpers {
    static func generatePDFThumbnail(from url: URL, size: CGSize = CGSize(width: 48, height: 48)) async -> UIImage? {
        let accessing = url.startAccessingSecurityScopedResource()
        defer { if accessing { url.stopAccessingSecurityScopedResource() } }
        
        return await withCheckedContinuation { continuation in
            DispatchQueue.global(qos: .userInitiated).async {
                guard let document = PDFDocument(url: url),
                      let page = document.page(at: 0) else {
                    continuation.resume(returning: nil)
                    return
                }
                
                let pageBounds = page.bounds(for: .mediaBox)
                let scale = min(size.width / pageBounds.width, size.height / pageBounds.height)
                let thumbnailSize = CGSize(width: pageBounds.width * scale, height: pageBounds.height * scale)
                let thumbnail = page.thumbnail(of: thumbnailSize, for: .mediaBox)
                continuation.resume(returning: thumbnail)
            }
        }
    }
    
    static func getPDFPageCount(from url: URL) -> Int? {
        let accessing = url.startAccessingSecurityScopedResource()
        defer { if accessing { url.stopAccessingSecurityScopedResource() } }
        guard let document = PDFDocument(url: url) else { return nil }
        return document.pageCount
    }
    
    static func generateFallbackIcon(for mimeType: String) -> UIImage? {
        let config = UIImage.SymbolConfiguration(pointSize: 32, weight: .regular)
        if mimeType.contains("pdf") {
            return UIImage(systemName: "doc.fill", withConfiguration: config)
        } else if mimeType.contains("text") {
            return UIImage(systemName: "doc.text.fill", withConfiguration: config)
        } else {
            return UIImage(systemName: "doc.fill", withConfiguration: config)
        }
    }
    
    static func getMIMEType(from url: URL) -> String {
        switch url.pathExtension.lowercased() {
        case "pdf": return "application/pdf"
        case "txt": return "text/plain"
        default: return "application/octet-stream"
        }
    }
    
    static func createAttachment(from url: URL) async -> Attachment? {
        let filename = url.lastPathComponent
        let mimeType = getMIMEType(from: url)
        
        var thumbnail: UIImage?
        var pageCount: Int?
        
        if mimeType.contains("pdf") {
            thumbnail = await generatePDFThumbnail(from: url)
            pageCount = getPDFPageCount(from: url)
        }
        
        if thumbnail == nil {
            thumbnail = generateFallbackIcon(for: mimeType)
        }
        
        return Attachment(
            fileURL: url,
            filename: filename,
            thumbnail: thumbnail,
            mimeType: mimeType,
            pageCount: pageCount
        )
    }
    
    static func isSupportedFileType(_ url: URL) -> Bool {
        let supportedExtensions = ["pdf", "txt"]
        return supportedExtensions.contains(url.pathExtension.lowercased())
    }
}

