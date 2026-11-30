.class Lcom/apkvision/mc4av/Gamepad$1;
.super Ljava/lang/Object;
.source "Gamepad.java"

# interfaces
.implements Landroid/hardware/input/InputManager$InputDeviceListener;


# annotations
.annotation system Ldalvik/annotation/EnclosingMethod;
    value = Lcom/apkvision/mc4av/Gamepad;->attach(Landroid/app/Activity;)V
.end annotation

.annotation system Ldalvik/annotation/InnerClass;
    accessFlags = 0x0
    name = null
.end annotation


# direct methods
.method constructor <init>()V
    .locals 0

    .line 71
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method


# virtual methods
.method public onInputDeviceAdded(I)V
    .locals 0

    .line 72
    return-void
.end method

.method public onInputDeviceChanged(I)V
    .locals 0

    .line 73
    return-void
.end method

.method public onInputDeviceRemoved(I)V
    .locals 0

    .line 75
    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->access$000()Z

    move-result p1

    if-eqz p1, :cond_0

    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->access$100()Z

    move-result p1

    if-nez p1, :cond_0

    invoke-static {}, Lcom/apkvision/mc4av/Gamepad;->access$200()Z

    move-result p1

    if-nez p1, :cond_0

    const/4 p1, 0x0

    invoke-static {p1}, Lcom/apkvision/mc4av/Gamepad;->access$300(Z)V

    .line 76
    :cond_0
    return-void
.end method
