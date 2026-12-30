package com.dk.betterbiomes.mixin;

import com.dk.betterbiomes.entity.ButtercupCow;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Пчёлы считают лютиковую корову «цветком»: позиция, занятая взрослой
 * ButtercupCow, проходит проверку Bee#isFlowerValid, поэтому стандартный
 * pollinate-цикл (BeePollinateGoal / BeeGoToKnownFlowerGoal) не сбрасывается,
 * пока пчела «опыляет» корову.
 */
@Mixin(Bee.class)
public abstract class BeeMixin {

    @Inject(method = "isFlowerValid", at = @At("HEAD"), cancellable = true)
    private void betterbiomes$buttercupCowIsValidFlower(BlockPos pos, CallbackInfoReturnable<Boolean> cir) {
        Bee bee = (Bee) (Object) this;
        // Допуск 3 блока: корова бродит, и pollinate-цикл (400 тиков до нектара)
        // не должен сбрасываться при каждом её шаге.
        boolean cowHere = !bee.level()
                .getEntitiesOfClass(ButtercupCow.class, new AABB(pos).inflate(3.0D),
                        cow -> cow.isAlive() && !cow.isBaby())
                .isEmpty();
        if (cowHere) {
            cir.setReturnValue(true);
        }
    }
}
