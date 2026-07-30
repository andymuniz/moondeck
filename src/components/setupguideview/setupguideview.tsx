import { BuddyStatusField, SettingsLoadingField } from "../shared";
import { DialogBody, DialogButton, DialogControlsSection, DialogControlsSectionHeader, Field, Navigation } from "@decky/ui";
import { FC } from "react";
import { MoonDeckLaunchButtonShell } from "../moondecklaunchbutton";
import { useCurrentSettings } from "../../hooks";

const moondeckBuddyLink = "https://github.com/andymuniz/moondeck-buddy/releases";
const vibepolloSetupLink = "https://github.com/andymuniz/moondeck/blob/main/docs/vibepollo-setup.md";

export const SetupGuideView: FC = () => {
  const settings = useCurrentSettings();
  if (settings === null) {
    return <SettingsLoadingField />;
  }

  return (
    <DialogBody>
      <DialogControlsSection>
        <DialogControlsSectionHeader>How to get this plugin working?</DialogControlsSectionHeader>
        <Field
          label="Step 1 - Install Vibepollo on the Windows host"
          description="Vibepollo is the streaming host. Add MoonDeckStream to its Applications page as described in the Vibepollo setup guide."
          focusable={true}
        >
          <DialogButton onClick={() => { Navigation.NavigateToExternalWeb(vibepolloSetupLink); }}>Open guide</DialogButton>
        </Field>
        <Field
          label="Step 2 - Install MoonDeckBuddy on the Windows host"
          description="Install the Vibepollo-compatible release, allow private-network access, and verify that its tray icon is running."
        >
          <DialogButton onClick={() => { Navigation.NavigateToExternalWeb(moondeckBuddyLink); }}>Click me!</DialogButton>
        </Field>
        <Field
          label="Step 3 - Install and pair Moonlight on Steam Deck"
          description="Install the official Moonlight Flatpak from Discover, then pair it with Vibepollo."
          focusable={true}
        />
        <Field
          label="Step 4 - Scan for the host PC on the local network"
          description="On the left navigation panel go to &quot;Host Selection&quot;, click scan button and select your host PC."
          focusable={true}
        />
        <Field
          label="Step 5 - Pair MoonDeck with Buddy"
          description="In the &quot;Host Selection&quot; you should see that the Buddy is waiting to be paired (see example above). Simply click the &quot;Pair&quot; button and enter the PIN key on the host PC (if you see some other status indicator, check the &quot;Status Indicators&quot; page on the left)."
          childrenLayout="below"
          spacingBetweenLabelAndChild="none"
          focusable={true}
        >
          <BuddyStatusField label="Status" status="NotPaired" isRefreshing={false} noSeparator={true} />
        </Field>
        <Field
          label="Step 6 - Verify that the pairing was successful"
          description="If the pairing was successful, you will see the previous panel change to this ^. Otherwise try again."
          childrenLayout="below"
          spacingBetweenLabelAndChild="none"
          focusable={true}
        >
          <BuddyStatusField label="Status" status="Online" isRefreshing={false} noSeparator={true} />
        </Field>
        <Field
          label="Step 7 - Launch the game via MoonDeck"
          description="Go to any of your owned games and click the button with the MoonDeck icon!"
          focusable={true}
        >
          <MoonDeckLaunchButtonShell buttonStyle={settings.buttonStyle} />
        </Field>
      </DialogControlsSection>
      <DialogControlsSection>
        <DialogControlsSectionHeader>Troubleshooting</DialogControlsSectionHeader>
        <Field label="If you encounter any issues, be sure to check this!">
          <DialogButton onClick={() => { Navigation.NavigateToExternalWeb(vibepolloSetupLink); }}>Click me!</DialogButton>
        </Field>
      </DialogControlsSection>
    </DialogBody>
  );
};
