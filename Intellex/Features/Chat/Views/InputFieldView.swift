//
//  InputFieldView.swift
//  Intellex
//
//  Created by isdp on 11/12/25.
//

import SwiftUI

struct InputFieldView: View {
    @Binding var text: String
    var isLoading: Bool
    var onSend: () -> Void
    
    var body: some View {
        HStack {
            TextField("Type your question...", text: $text, axis: .vertical)
                .textFieldStyle(.roundedBorder)
                .lineLimit(1...3)
            
            Button {
                onSend()
            } label: {
                if isLoading {
                    ProgressView()
                } else {
                    Image(systemName: "paperplane.fill")
                }
            }
            .disabled(isLoading || text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
        }
        .padding(.vertical, 8)
    }
}
