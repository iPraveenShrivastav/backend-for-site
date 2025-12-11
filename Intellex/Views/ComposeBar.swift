import SwiftUI
import UniformTypeIdentifiers

struct ComposeBar: View {
    @Binding var text: String
    @Binding var attachments: [Attachment]
    @FocusState.Binding var isFocused: Bool
    
    let onAttach: () -> Void
    let onRemoveAttachment: (Attachment) -> Void
    let onSend: () -> Void
    let onPreviewAttachment: (Attachment) -> Void
    
    private let minTextHeight: CGFloat = 20
    private let maxTextHeight: CGFloat = 100
    private let maxAttachments = 3
    
    var body: some View {
        VStack(spacing: 0) {
            Divider()
            VStack(spacing: 4) {
                HStack(alignment: .bottom, spacing: 10) {
                    Button(action: onAttach) {
                        Image(systemName: "plus.circle.fill")
                            .font(.title3)
                            .foregroundColor(attachments.count >= maxAttachments ? .secondary : .accentColor)
                            .frame(width: 28, height: 28)
                    }
                    .buttonStyle(.plain)
                    .disabled(attachments.count >= maxAttachments)
                    
                    textInputView
                    
                    Button(action: onSend) {
                        Image(systemName: "paperplane.fill")
                            .font(.callout)
                            .foregroundColor(canSend ? .accentColor : .secondary)
                            .frame(width: 28, height: 28)
                    }
                    .buttonStyle(.plain)
                    .disabled(!canSend)
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 6)
            }
        }
        .background(Color(.systemBackground))
        .animation(.easeInOut(duration: 0.2), value: attachments.count)
    }
    
    private var textInputView: some View {
        VStack(alignment: .leading, spacing: 0) {
            if !attachments.isEmpty {
                LazyVStack(alignment: .leading, spacing: 4) {
                    ForEach(attachments) { attachment in
                        AttachmentChip(
                            attachment: attachment,
                            onRemove: { onRemoveAttachment(attachment) },
                            onTap: { onPreviewAttachment(attachment) }
                        )
                    }
                }
                .padding(.horizontal, 6)
                .padding(.top, 4)
                .transition(.scale.combined(with: .opacity))
            }
            
            ZStack(alignment: .topLeading) {
                if text.isEmpty && attachments.isEmpty {
                    Text("Ask Anything…")
                        .foregroundColor(.secondary)
                        .font(.system(size: 13))
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                }
                
                TextEditor(text: $text)
                    .focused($isFocused)
                    .font(.system(size: 13))
                    .frame(minHeight: minTextHeight, maxHeight: maxTextHeight)
                    .scrollContentBackground(.hidden)
                    .padding(.horizontal, 6)
                    .padding(.vertical, 2)
            }
        }
        .background(Color(.systemGray6))
        .cornerRadius(16)
        .overlay(
            RoundedRectangle(cornerRadius: 16)
                .stroke(Color.gray.opacity(0.2), lineWidth: 1)
        )
    }
    
    private var canSend: Bool {
        !text.isBlankOrEmpty
    }
}

