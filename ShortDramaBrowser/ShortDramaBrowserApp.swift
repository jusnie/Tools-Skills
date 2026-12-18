import SwiftUI

@main
struct ShortDramaBrowserApp: App {
    private let homeSite = DramaSite(
        id: "shorts",
        name: "Shorts",
        detail: "Watch short dramas on Shorts",
        url: URL(string: "https://www.shorts-drama.com/")!
    )

    var body: some Scene {
        WindowGroup {
            DramaWebView(site: homeSite)
        }
    }
}
