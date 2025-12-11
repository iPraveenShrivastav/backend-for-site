import SwiftUI

struct AttachmentPreviewCard: View {
    let attachment: Attachment
    let onRemove: () -> Void
    let onTap: () -> Void
    
    var body: some View {
        HStack(spacing: 12) {
            thumbnailView
                .frame(width: 48, height: 48)
                .cornerRadius(8)
                .overlay(
                    RoundedRectangle(cornerRadius: 8)
                        .stroke(Color.gray.opacity(0.2), lineWidth: 1)
                )
            
            VStack(alignment: .leading, spacing: 2) {
                Text(attachment.filename)
                    .font(.subheadline)
                    .fontWeight(.medium)
                    .foregroundColor(.primary)
                    .lineLimit(1)
                    .truncationMode(.middle)
                
                if let pageCount = attachment.pageCount {
                    Text("\(attachment.filename.split(separator: ".").last?.uppercased() ?? "PDF") — p.\(pageCount)")
                        .font(.caption)
                        .foregroundColor(.secondary)
                } else {
                    Text(attachment.mimeType.split(separator: "/").last?.uppercased() ?? "FILE")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
            }
            
            Spacer()
            
            Button(action: onRemove) {
                Image(systemName: "xmark.circle.fill")
                    .font(.title3)
                    .foregroundColor(.secondary)
                    .frame(width: 24, height: 24)
            }
            .buttonStyle(.plain)
        }
        .padding(12)
        .background(Color(.systemBackground))
        .cornerRadius(12)
        .shadow(color: Color.black.opacity(0.1), radius: 4, x: 0, y: 2)
        .contentShape(Rectangle())
        .onTapGesture(perform: onTap)
    }
    
    @ViewBuilder
    private var thumbnailView: some View {
        if let thumbnail = attachment.thumbnail {
            Image(uiImage: thumbnail)
                .resizable()
                .aspectRatio(contentMode: .fill)
                .frame(width: 48, height: 48)
                .clipped()
        } else {
            Image(systemName: attachment.mimeType.contains("pdf") ? "doc.fill" : "doc.text.fill")
                .font(.title2)
                .foregroundColor(.secondary)
                .frame(width: 48, height: 48)
                .background(Color(.systemGray5))
        }
    }
}

