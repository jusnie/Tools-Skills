# Short Drama Browser (iOS)

A small iOS app shell that lets users choose a short-drama website and opens it in an in-app browser. It does not add advertising, but it also does not block or remove ads served by the selected site.

## Included sites

- Shorts — https://www.shorts-drama.com/
- Streaming Verticals — https://www.streamingverticals.com/

These are links to third-party services. Their availability, login requirements, pricing, content rights, and ad behavior are controlled by those services and may change. Review each service's terms before using or distributing this app.

## Build

This repository contains the Swift source and a minimal Xcode project. Build it on macOS with Xcode. An unsigned build is only an intermediate artifact; iOS devices generally require an appropriately signed app to install. This repo does not include certificates or provisioning profiles.

1. Open `ShortDramaBrowser.xcodeproj` in Xcode.
2. Select the `ShortDramaBrowser` target and set a unique Bundle Identifier.
3. Build for a physical iPhone or archive for distribution.
4. Sign using your own Apple developer identity or a supported sideloading workflow.

The app uses `WKWebView` and normal website behavior, including site cookies and ads. No ad-blocking, paywall bypass, credential capture, or content downloading is implemented.
