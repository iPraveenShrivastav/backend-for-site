import SwiftUI

struct QuickActionChip: View {
    let action: QuickAction
    let onTap: () -> Void
    
    var body: some View {
        Button(action: onTap) {
            Text(action.title)
                .font(.body)
                .foregroundColor(.primary)
                .multilineTextAlignment(.leading)
                .padding(.horizontal, 14)
                .padding(.vertical, 12)
                .frame(minHeight: 44)
                .background(Color.chipBackground)
                .cornerRadius(22)
        }
        .buttonStyle(.plain)
        .accessibilityLabel(action.title)
    }
}

