import { Ionicons } from '@expo/vector-icons';
import React, { useState } from 'react';
import {
  Image,
  Modal,
  Pressable,
  ScrollView,
  Text,
  useWindowDimensions,
  View,
} from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

/**
 * A profile's photos, shown rather than merely stored.
 *
 * They were only ever visible inside the swipe card and the editor, so your
 * own profile and the people on a trip roster showed a single circular
 * thumbnail no matter how many pictures they had uploaded. This is the strip
 * both of those places render, plus the full-screen viewer a tap opens —
 * thumbnails alone are too small to decide anything by.
 */
interface PhotoGalleryProps {
  /** Display order; the first is normally the avatar. Empty renders nothing. */
  photos: string[];
  /** Thumbnail edge length in points. */
  size?: number;
  /** Announced by the viewer, e.g. "Priya's photos". */
  label?: string;
  /** Inset of the first and last thumbnail; match the container's own gutter. */
  edgePadding?: number;
}

export function PhotoGallery({
  photos,
  size = 84,
  label = 'Photos',
  edgePadding = 20,
}: PhotoGalleryProps) {
  const [viewerIndex, setViewerIndex] = useState<number | null>(null);
  const { width } = useWindowDimensions();
  /*
    Read here, in the app's own tree, rather than with a SafeAreaView inside
    the Modal: a Modal is a separate view hierarchy that the provider does not
    reach, so the insets came back as zero and the close button sat under the
    status bar.
  */
  const insets = useSafeAreaInsets();

  if (photos.length === 0) return null;

  const open = viewerIndex !== null;
  const current = viewerIndex ?? 0;

  return (
    <>
      <ScrollView
        horizontal
        showsHorizontalScrollIndicator={false}
        // The strip is edge-to-edge, so the padding lives on the content and
        // the first photo does not sit flush against the screen edge.
        contentContainerStyle={{ paddingHorizontal: edgePadding }}
      >
        {photos.map((uri, i) => (
          <Pressable
            key={`${uri}-${i}`}
            accessibilityRole="imagebutton"
            accessibilityLabel={`${label}, ${i + 1} of ${photos.length}`}
            onPress={() => setViewerIndex(i)}
            style={{ width: size, height: size }}
            className="mr-2 overflow-hidden rounded-2xl bg-ink-100"
          >
            <Image
              accessibilityIgnoresInvertColors
              source={{ uri }}
              style={{ width: size, height: size }}
              resizeMode="cover"
            />
          </Pressable>
        ))}
      </ScrollView>

      <Modal
        visible={open}
        transparent={false}
        animationType="fade"
        onRequestClose={() => setViewerIndex(null)}
      >
        <View className="flex-1 bg-ink-900">
          <View
            style={{ paddingTop: insets.top }}
            className="absolute inset-x-0 top-0 z-10"
          >
            <View className="flex-row items-center justify-between px-5 py-3">
              <Text className="text-sm font-semibold text-white">
                {current + 1} / {photos.length}
              </Text>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Close photo"
                onPress={() => setViewerIndex(null)}
                hitSlop={12}
              >
                <Ionicons name="close" size={28} color="#FFFFFF" />
              </Pressable>
            </View>
          </View>

          {/*
            Paged horizontally so a swipe moves between photos, which is what
            the gesture means everywhere else a photo is full screen.
          */}
          <ScrollView
            horizontal
            pagingEnabled
            showsHorizontalScrollIndicator={false}
            contentOffset={{ x: current * width, y: 0 }}
            onMomentumScrollEnd={(event) =>
              setViewerIndex(Math.round(event.nativeEvent.contentOffset.x / width))
            }
          >
            {photos.map((uri, i) => (
              <View
                key={`${uri}-${i}`}
                style={{ width, paddingTop: insets.top, paddingBottom: insets.bottom }}
                className="flex-1 justify-center"
              >
                <Image
                  accessibilityIgnoresInvertColors
                  source={{ uri }}
                  style={{ width, height: '100%' }}
                  resizeMode="contain"
                />
              </View>
            ))}
          </ScrollView>
        </View>
      </Modal>
    </>
  );
}

/** The display order a profile's pictures are shown in: avatar, then the rest. */
export function galleryFor(
  avatarUrl: string | null | undefined,
  photos: string[] | null | undefined,
): string[] {
  return [avatarUrl, ...(photos ?? [])].filter((url): url is string => Boolean(url));
}
